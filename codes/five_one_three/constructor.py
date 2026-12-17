from qeclib.checkmatrix import CheckMatrix
from qeclib.scene import checkmatrix_scene

STABILIZERS = ["XZZX_", "_XZZX", "X_XZZ", "ZX_XZ"]
LOGICAL_OPERATORS = [
    {
        "label": "Xbar",
        "pauli": "XXXXX",
        "minimal_equivalent": "_YY_X",
        "type": "X",
        "support": [0, 1, 2, 3, 4],
        "minimal_support": [1, 2, 4],
    },
    {
        "label": "Zbar",
        "pauli": "ZZZZZ",
        "minimal_equivalent": "Y__YZ",
        "type": "Z",
        "support": [0, 1, 2, 3, 4],
        "minimal_support": [0, 3, 4],
    },
]
QUBIT_COORDS = [
    [0.0, -1.0],
    [0.951, -0.309],
    [0.588, 0.809],
    [-0.588, 0.809],
    [-0.951, -0.309],
]
CHECK_POSITIONS = [
    [0.0, -0.45],
    [0.428, -0.139],
    [0.265, 0.364],
    [-0.265, 0.364],
]


def build():
    cm = CheckMatrix.from_paulis(STABILIZERS)
    cm.validate()
    scene = checkmatrix_scene(
        cm,
        coords=QUBIT_COORDS,
        check_positions=CHECK_POSITIONS,
        node_labels=[f"cyclic position {index}" for index in range(cm.n)],
        origin_method="checkmatrix-incidence-scene-v1",
    )
    return {
        "checkmatrix": cm,
        "logical_operators": [dict(logical) for logical in LOGICAL_OPERATORS],
        "scene": scene,
    }
