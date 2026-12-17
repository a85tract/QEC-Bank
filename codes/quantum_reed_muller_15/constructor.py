"""Executable punctured RM(1,4) presentation of the [[15,1,3]] QRM code."""

import numpy as np

from qeclib import gf2
from qeclib.checkmatrix import CheckMatrix
from qeclib.scene import checkmatrix_scene


# Qubit q indexes the nonzero four-bit vector whose integer value is q + 1.
# The most-significant coordinate is row zero. This declared order fixes every
# later stabilizer, logical representative, and transversal-phase convention.
EVALUATION_POINTS = np.array(
    [
        [(value >> shift) & 1 for shift in range(3, -1, -1)]
        for value in range(1, 16)
    ],
    dtype=np.uint8,
)
X_CHECKS = EVALUATION_POINTS.T.copy()

# The odd row selects the logical-X coset. Z checks are exactly the binary
# vectors orthogonal to both that row and all four X checks.
LOGICAL_X = np.ones(15, dtype=np.uint8)
Z_CHECKS = gf2.nullspace(np.vstack([X_CHECKS, LOGICAL_X]))

# 0001 + 0010 + 0011 = 0000, so this weight-three Z operator commutes with
# every coordinate-evaluation X check. Its odd overlap with LOGICAL_X fixes it
# as the paired logical Z rather than a Z stabilizer.
LOGICAL_Z = np.zeros(15, dtype=np.uint8)
LOGICAL_Z[:3] = 1


def build() -> dict:
    """Return the fixed CSS check matrix and its exact incidence scene."""
    checkmatrix = CheckMatrix.from_css(X_CHECKS.copy(), Z_CHECKS.copy())
    checkmatrix.validate()
    scene = checkmatrix_scene(
        checkmatrix,
        node_labels=[
            f"q{index} · {value:04b}"
            for index, value in enumerate(range(1, 16))
        ],
        origin_method="quantum-rm15-punctured-evaluation-incidence-v1",
    )
    return {"checkmatrix": checkmatrix, "scene": scene}
