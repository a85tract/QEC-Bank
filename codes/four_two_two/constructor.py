from qeclib.checkmatrix import CheckMatrix
from qeclib.scene import checkmatrix_scene

STABILIZERS = ["XXXX", "ZZZZ"]
COORDS = [[-1.0, 1.0], [-1.0, -1.0], [1.0, 1.0], [1.0, -1.0]]
LOGICAL_OPERATORS = [
    {"label": "Xbar_1", "pauli": "XX__", "type": "X", "support": [0, 1]},
    {"label": "Zbar_1", "pauli": "_Z_Z", "type": "Z", "support": [1, 3]},
    {"label": "Xbar_2", "pauli": "X_X_", "type": "X", "support": [0, 2]},
    {"label": "Zbar_2", "pauli": "__ZZ", "type": "Z", "support": [2, 3]},
]
LOGICAL_CODEWORDS = {
    "00": ["0000", "1111"],
    "01": ["1010", "0101"],
    "10": ["1100", "0011"],
    "11": ["0110", "1001"],
}


def _lattice_data():
    return {
        "coords": [list(point) for point in COORDS],
        "checks": [
            {"type": "X", "support": [0, 1, 2, 3]},
            {"type": "Z", "support": [0, 1, 2, 3]},
        ],
        "logicalOperators": [
            {
                "label": logical["label"],
                "type": logical["type"],
                "support": list(logical["support"]),
                "path": [COORDS[index] for index in logical["support"]],
            }
            for logical in LOGICAL_OPERATORS
        ],
    }


def build():
    cm = CheckMatrix.from_paulis(STABILIZERS)
    cm.validate()
    scene = checkmatrix_scene(
        cm,
        coords=COORDS,
        check_positions=[[0.0, -0.3], [0.0, 0.3]],
        node_labels=[f"data qubit {index}" for index in range(cm.n)],
        origin_method="checkmatrix-incidence-scene-v1",
    )
    return {
        "checkmatrix": cm,
        "lattice": _lattice_data(),
        "logical_operators": [dict(logical) for logical in LOGICAL_OPERATORS],
        "logical_codewords": {
            label: list(terms) for label, terms in LOGICAL_CODEWORDS.items()
        },
        "scene": scene,
    }
