"""Executable stabilizer presentation of the fixed nine-qubit Shor block.

Qubits use row-major order across three repetition blocks.  The first six
stabilizers are the within-block ``ZZ`` parities; the final two compare the
``X`` parity of neighboring blocks.  The declared logical convention matches
Shor's encoded basis: logical X has one ``Z`` in every block, while logical Z
is an ``X`` string across one complete block.
"""

from __future__ import annotations

import numpy as np

from qeclib import gf2
from qeclib.checkmatrix import CheckMatrix
from qeclib.pauli import Pauli
from qeclib.scene import checkmatrix_scene

STABILIZERS = (
    "ZZ_______",
    "_ZZ______",
    "___ZZ____",
    "____ZZ___",
    "______ZZ_",
    "_______ZZ",
    "XXXXXX___",
    "___XXXXXX",
)
LOGICAL_PAULIS = {
    "X": "Z__Z__Z__",
    "Z": "XXX______",
}
QUBIT_COORDS = [
    [float(position), float(-block)]
    for block in range(3)
    for position in range(3)
]
CHECK_POSITIONS = [
    [0.5, 0.0],
    [1.5, 0.0],
    [0.5, -1.0],
    [1.5, -1.0],
    [0.5, -2.0],
    [1.5, -2.0],
    [2.7, -0.5],
    [2.7, -1.5],
]


def _symplectic_product(first: np.ndarray, second: np.ndarray) -> int:
    n = len(first) // 2
    return int((first[:n] @ second[n:] + first[n:] @ second[:n]) % 2)


def logical_paulis() -> dict[str, Pauli]:
    """Return the declared anticommuting logical pair in encoded-basis names."""
    return {
        name: Pauli.from_str(operator)
        for name, operator in LOGICAL_PAULIS.items()
    }


def _validate_logicals(checkmatrix: CheckMatrix) -> None:
    logicals = logical_paulis()
    rows = {
        name: pauli.symplectic()
        for name, pauli in logicals.items()
    }
    for name, row in rows.items():
        if any(_symplectic_product(row, stabilizer) for stabilizer in checkmatrix.stab):
            raise ValueError(f"declared logical {name} does not commute with the stabilizer")
        if gf2.in_rowspace(row, checkmatrix.stab):
            raise ValueError(f"declared logical {name} is a stabilizer")
    if _symplectic_product(rows["X"], rows["Z"]) != 1:
        raise ValueError("declared Shor logical pair must anticommute")


def build() -> dict:
    """Return the fixed check matrix and its exact incidence scene."""
    cm = CheckMatrix.from_paulis(STABILIZERS)
    cm.validate()
    _validate_logicals(cm)
    scene = checkmatrix_scene(
        cm,
        coords=QUBIT_COORDS,
        check_positions=CHECK_POSITIONS,
        node_labels=[
            f"block {index // 3}, position {index % 3}"
            for index in range(cm.n)
        ],
        origin_method="checkmatrix-incidence-scene-v1",
    )
    return {"checkmatrix": cm, "scene": scene}
