"""Executable CSS presentation of the [[15,7,3]] quantum Hamming block.

Qubit ``q`` is the nonzero four-bit vector with integer value ``q + 1``.
The most-significant coordinate is row zero. This is the same declared order
used by ``codes/quantum_reed_muller_15`` so their stabilizer containment is a
literal, testable row-space statement rather than a comparison up to an
unstated permutation.
"""

from __future__ import annotations

import numpy as np

from qeclib import gf2
from qeclib.checkmatrix import CheckMatrix
from qeclib.scene import checkmatrix_scene


NONZERO_VECTORS = np.array(
    [
        [(value >> shift) & 1 for shift in range(3, -1, -1)]
        for value in range(1, 16)
    ],
    dtype=np.uint8,
)
HAMMING_CHECKS = NONZERO_VECTORS.T.copy()
ALL_ONE = np.ones(15, dtype=np.uint8)


def _rowspace_complement(subspace: np.ndarray, space: np.ndarray) -> np.ndarray:
    """Return deterministic rows that extend ``subspace`` to ``space``."""
    span = np.asarray(subspace, dtype=np.uint8).copy()
    added = []
    for row in np.asarray(space, dtype=np.uint8):
        if not gf2.in_rowspace(row, span):
            added.append(row.copy())
            span = np.vstack([span, row])
    if not added:
        return np.zeros((0, space.shape[1]), dtype=np.uint8)
    return np.asarray(added, dtype=np.uint8)


def reed_muller_gauge_out_witness() -> dict:
    """Return the explicit Z-row extension from Hamming to RM(1,4).

    The target Z space is orthogonal to the four coordinate rows and the odd
    all-one logical-X row. The six returned complement rows are independent
    modulo the Hamming Z stabilizers. Adding them fixes six of the seven
    Hamming logical degrees of freedom and reproduces the target stabilizer
    row space used by ``codes/quantum_reed_muller_15``.
    """
    target_z_checks = gf2.nullspace(np.vstack([HAMMING_CHECKS, ALL_ONE]))
    added_z_checks = _rowspace_complement(HAMMING_CHECKS, target_z_checks)
    return {
        "shared_x_checks": HAMMING_CHECKS.copy(),
        "source_z_checks": HAMMING_CHECKS.copy(),
        "added_z_checks": added_z_checks,
        "target_z_checks": target_z_checks,
    }


def build() -> dict:
    """Return the fixed CSS check matrix and exact incidence scene."""
    checkmatrix = CheckMatrix.from_css(
        HAMMING_CHECKS.copy(),
        HAMMING_CHECKS.copy(),
    )
    checkmatrix.validate()
    scene = checkmatrix_scene(
        checkmatrix,
        node_labels=[
            f"q{index} · {value:04b}"
            for index, value in enumerate(range(1, 16))
        ],
        origin_method="quantum-hamming-15-nonzero-column-incidence-v1",
    )
    return {"checkmatrix": checkmatrix, "scene": scene}
