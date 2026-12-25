"""Executable finite-chain quantum repetition-code family."""

from __future__ import annotations

import numpy as np

from qeclib import gf2
from qeclib.checkmatrix import CheckMatrix
from qeclib.constructions import rep_parity
from qeclib.scene import scene_data


_BASES = {"bit-flip", "phase-flip"}


def _validated_length(L: int) -> int:
    if type(L) is not int or L < 2:
        raise ValueError("L must be an integer >= 2")
    return L


def _validated_basis(basis: str) -> str:
    if basis not in _BASES:
        raise ValueError("basis must be 'bit-flip' or 'phase-flip'")
    return basis


def _symplectic(n: int, kind: str, support: list[int]) -> np.ndarray:
    row = np.zeros(2 * n, dtype=np.uint8)
    offset = 0 if kind == "X" else n
    row[offset + np.asarray(support, dtype=int)] = 1
    return row


def _symplectic_product(first: np.ndarray, second: np.ndarray) -> int:
    n = len(first) // 2
    return int((first[:n] @ second[n:] + first[n:] @ second[:n]) % 2)


def logical_supports(L: int, basis: str) -> list[dict]:
    """Return the protected string first and its weight-one conjugate second."""
    L = _validated_length(L)
    basis = _validated_basis(basis)
    protected_kind, conjugate_kind = (
        ("X", "Z") if basis == "bit-flip" else ("Z", "X")
    )
    coords = [[float(qubit), 0.0] for qubit in range(L)]
    return [
        {
            "type": protected_kind,
            "label": f"Protected logical {protected_kind} string",
            "support": list(range(L)),
            "path": coords,
        },
        {
            "type": conjugate_kind,
            "label": f"Weight-one conjugate logical {conjugate_kind}",
            "support": [0],
            "path": [[0.0, -0.32], [0.0, 0.32]],
        },
    ]


def _validate_logicals(checkmatrix: CheckMatrix, logicals: list[dict]) -> None:
    rows = [
        _symplectic(checkmatrix.n, logical["type"], logical["support"])
        for logical in logicals
    ]
    for row in rows:
        if any(_symplectic_product(row, stabilizer) for stabilizer in checkmatrix.stab):
            raise ValueError("declared logical does not commute with the stabilizer")
        if gf2.in_rowspace(row, checkmatrix.stab):
            raise ValueError("declared logical is contained in the stabilizer span")
    if _symplectic_product(rows[0], rows[1]) != 1:
        raise ValueError("declared repetition-code logical pair must anticommute")


def _lattice(L: int, basis: str, parity: np.ndarray) -> dict:
    check_kind = "Z" if basis == "bit-flip" else "X"
    coords = [[float(qubit), 0.0] for qubit in range(L)]
    return {
        "coords": coords,
        "checks": [
            {
                "type": check_kind,
                "support": [int(qubit) for qubit in row.nonzero()[0]],
            }
            for row in parity
        ],
        "logicalOperators": logical_supports(L, basis),
        "layout": {
            "kind": "open",
            "origin": [0.0, 0.0],
            "checkAnchors": [
                [float(check) + 0.5, 0.0]
                for check in range(L - 1)
            ],
            "checkStyles": {"X": "segment", "Z": "segment"},
        },
    }


def build(L: int = 3, basis: str = "bit-flip") -> dict:
    """Build one open repetition chain in the requested Pauli convention."""
    L = _validated_length(L)
    basis = _validated_basis(basis)
    parity = rep_parity(L)
    empty = np.zeros((0, L), dtype=np.uint8)
    hx, hz = (empty, parity) if basis == "bit-flip" else (parity, empty)
    checkmatrix = CheckMatrix.from_css(hx, hz)
    checkmatrix.validate()
    logicals = logical_supports(L, basis)
    _validate_logicals(checkmatrix, logicals)
    lattice = _lattice(L, basis, parity)
    scene = scene_data(lattice=lattice)
    return {
        "checkmatrix": checkmatrix,
        "lattice": lattice,
        "scene": scene,
    }
