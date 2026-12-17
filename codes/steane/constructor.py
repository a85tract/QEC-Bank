"""Executable [[7,1,3]] Steane code in its self-dual Hamming-CSS convention."""

import numpy as np

from qeclib.checkmatrix import CheckMatrix


# Columns are the seven nonzero binary triples, in the qubit order used by
# the lattice and the syndrome walk. The three rows span the [7,3,4] simplex
# code and serve as both X- and Z-check supports.
HAMMING_PARITY_CHECK = np.array(
    [
        [0, 0, 0, 1, 1, 1, 1],
        [0, 1, 1, 0, 0, 1, 1],
        [1, 0, 1, 0, 1, 0, 1],
    ],
    dtype=np.uint8,
)

_COORDS = [
    [0, 0],
    [4, 0],
    [2, 3.4],
    [2, 0],
    [1, 1.7],
    [3, 1.7],
    [2, 1.1],
]


def _lattice(hx: np.ndarray, hz: np.ndarray) -> dict:
    """Return the smallest triangular color-code patch as JSON-safe data."""
    checks = [
        {"type": "X", "support": [int(q) for q in row.nonzero()[0]]}
        for row in hx
    ]
    checks += [
        {"type": "Z", "support": [int(q) for q in row.nonzero()[0]]}
        for row in hz
    ]
    return {"coords": [list(coord) for coord in _COORDS], "checks": checks}


def build() -> dict:
    """Return the fixed self-dual CSS check matrix and orienting geometry."""
    hx = HAMMING_PARITY_CHECK.copy()
    hz = HAMMING_PARITY_CHECK.copy()
    checkmatrix = CheckMatrix.from_css(hx, hz)
    checkmatrix.validate()
    return {
        "checkmatrix": checkmatrix,
        "lattice": _lattice(hx, hz),
    }
