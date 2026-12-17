"""Executable standard triangular 6.6.6 color-code family.

The constructor uses the three-color-boundary convention with odd code
distance ``distance >= 3``.  Integer lattice indices ``(row, column)`` fill a
triangle ``0 <= column <= row <= 3(distance - 1)/2``.  An index is a face
center when ``column mod 3 == 2 - (row mod 3)`` and a data-qubit site
otherwise.  This makes the boundary convention, qubit order, face order, and
logical representative deterministic rather than hiding them in a picture.
"""

from __future__ import annotations

import math

import numpy as np

from qeclib import gf2
from qeclib.checkmatrix import CheckMatrix
from qeclib.scene import validate_scene


BOUNDARY_CONVENTION = "three-color-triangle"
_FACE_OFFSETS = (
    (-1, -1),
    (-1, 0),
    (0, 1),
    (1, 1),
    (1, 0),
    (0, -1),
)
_FACE_COLORS = {0: "green", 1: "blue", 2: "red"}
_COLOR_STYLES = {"red": "X", "green": "Y", "blue": "Z"}


def _validate_distance(distance: int) -> int:
    if (
        isinstance(distance, bool)
        or not isinstance(distance, int)
        or distance < 3
        or distance % 2 == 0
    ):
        raise ValueError("distance must be an odd integer at least 3")
    return distance


def _validate_boundary(boundary: str) -> str:
    if boundary != BOUNDARY_CONVENTION:
        raise ValueError(
            f"boundary must be {BOUNDARY_CONVENTION!r}; "
            "other finite 6.6.6 boundaries are different code families"
        )
    return boundary


def _bound(distance: int) -> int:
    return 3 * (distance - 1) // 2


def _is_face(index: tuple[int, int]) -> bool:
    row, column = index
    return column % 3 == 2 - (row % 3)


def _in_bounds(index: tuple[int, int], bound: int) -> bool:
    row, column = index
    return 0 <= column <= row <= bound


def _coordinate(index: tuple[int, int]) -> list[float]:
    row, column = index
    return [float(column - row / 2), float(-math.sqrt(3) * row / 2)]


def site_indices(distance: int) -> list[tuple[int, int]]:
    """Return data-qubit lattice indices in row-major order."""
    distance = _validate_distance(distance)
    bound = _bound(distance)
    return [
        (row, column)
        for row in range(bound + 1)
        for column in range(row + 1)
        if not _is_face((row, column))
    ]


def plaquette_indices(distance: int) -> list[tuple[int, int]]:
    """Return face-center indices in row-major order."""
    distance = _validate_distance(distance)
    bound = _bound(distance)
    return [
        (row, column)
        for row in range(bound + 1)
        for column in range(row + 1)
        if _is_face((row, column))
    ]


def face_data(distance: int) -> list[dict]:
    """Return face color and ordered data-qubit support."""
    sites = site_indices(distance)
    site_to_qubit = {site: qubit for qubit, site in enumerate(sites)}
    bound = _bound(distance)
    faces = []
    for face in plaquette_indices(distance):
        support_indices = [
            (face[0] + row_offset, face[1] + column_offset)
            for row_offset, column_offset in _FACE_OFFSETS
        ]
        support = [
            site_to_qubit[index]
            for index in support_indices
            if _in_bounds(index, bound) and not _is_face(index)
        ]
        faces.append(
            {
                "index": face,
                "color": _FACE_COLORS[face[0] % 3],
                "support": support,
            }
        )
    return faces


def logical_support(distance: int) -> list[int]:
    """Return the left-boundary support shared by logical X and logical Z."""
    sites = site_indices(distance)
    return [qubit for qubit, (_, column) in enumerate(sites) if column == 0]


def _incidence_matrix(distance: int, faces: list[dict]) -> np.ndarray:
    n = len(site_indices(distance))
    matrix = np.zeros((len(faces), n), dtype=np.uint8)
    for row, face in enumerate(faces):
        matrix[row, face["support"]] = 1
    return matrix


def _operator_label(
    prefix: str,
    item: int,
    face: dict,
) -> str:
    support = ", ".join(str(qubit) for qubit in face["support"])
    row, column = face["index"]
    return (
        f"{prefix} {item}: {face['color']} face at ({row}, {column}); "
        f"support {{{support}}}."
    )


def _face_points(face: dict, coords: list[list[float]]) -> list[list[float]]:
    return [coords[qubit] for qubit in face["support"]]


def _scene(
    distance: int,
    faces: list[dict],
    coords: list[list[float]],
    logical: list[int],
) -> dict:
    face_count = len(faces)
    colored_faces = [
        {
            "id": f"color-face-{item}",
            "kind": "face",
            "points": _face_points(face, coords),
            "style": _COLOR_STYLES[face["color"]],
            "layer": "face-colors",
            "item": item,
            "hitPoint": _coordinate(face["index"]),
            "label": _operator_label("Color-class face", item, face),
        }
        for item, face in enumerate(faces)
    ]

    bound = _bound(distance)
    corners = {
        "top": _coordinate((0, 0)),
        "left": _coordinate((bound, 0)),
        "right": _coordinate((bound, bound)),
    }
    boundary_specs = [
        ("green", corners["top"], corners["left"]),
        ("blue", corners["left"], corners["right"]),
        ("red", corners["right"], corners["top"]),
    ]
    boundaries = []
    for offset, (color, start, end) in enumerate(boundary_specs):
        boundaries.append(
            {
                "id": f"boundary-{color}",
                "kind": "segment",
                "points": [start, end],
                "style": _COLOR_STYLES[color],
                "layer": "color-boundaries",
                "item": face_count + offset,
                "hitPoint": [
                    (start[0] + end[0]) / 2,
                    (start[1] + end[1]) / 2,
                ],
                "label": (
                    f"{color.capitalize()} color boundary: strings of the "
                    f"same color may terminate here."
                ),
            }
        )

    incidence = []
    for pauli_offset, pauli in enumerate(("X", "Z")):
        for face_item, face in enumerate(faces):
            item = pauli_offset * face_count + face_item
            incidence.append(
                {
                    "id": f"{pauli.lower()}-check-{face_item}",
                    "kind": "face",
                    "points": _face_points(face, coords),
                    "style": pauli,
                    "layer": f"{pauli.lower()}-checks",
                    "item": item,
                    "hitPoint": _coordinate(face["index"]),
                    "label": _operator_label(
                        f"{pauli} stabilizer",
                        face_item,
                        face,
                    ),
                }
            )

    logical_points = [coords[qubit] for qubit in logical]
    logicals = [
        {
            "id": f"logical-{pauli.lower()}",
            "kind": "polyline",
            "points": logical_points,
            "style": pauli,
            "layer": "logical-operators",
            "item": item,
            "hitPoint": logical_points[len(logical_points) // 2],
            "label": (
                f"Logical {pauli}: {pauli} on left-boundary qubits "
                f"{{{', '.join(str(qubit) for qubit in logical)}}}."
            ),
        }
        for item, pauli in enumerate(("X", "Z"))
    ]

    scene = {
        "schema": "qec-atlas-scene-v2",
        "dimension": 2,
        "origin": {
            "kind": "verified",
            "method": "color-666-three-color-triangle-scene-v1",
        },
        "coordinateSystem": {"kind": "cartesian", "origin": [0.0, 0.0]},
        "camera": {
            "fit": "contain",
            "padding": 0.12,
            "minZoom": 0.5,
            "maxZoom": 8.0,
        },
        "layers": [
            {
                "id": "data",
                "label": "Data qubits",
                "kind": "data",
                "defaultVisible": True,
            },
            {
                "id": "face-colors",
                "label": "Three-colored faces",
                "kind": "cells",
                "defaultVisible": True,
            },
            {
                "id": "color-boundaries",
                "label": "Color boundaries",
                "kind": "boundaries",
                "defaultVisible": True,
            },
            {
                "id": "x-checks",
                "label": "X face checks",
                "kind": "checks",
                "defaultVisible": True,
            },
            {
                "id": "z-checks",
                "label": "Z face checks",
                "kind": "checks",
                "defaultVisible": True,
            },
            {
                "id": "logical-operators",
                "label": "Boundary logical operators",
                "kind": "logicals",
                "defaultVisible": True,
            },
        ],
        "nodes": [
            {
                "id": f"q{qubit}",
                "position": point,
                "role": "data",
                "label": f"q{qubit}",
            }
            for qubit, point in enumerate(coords)
        ],
        "frames": [
            {
                "id": "colored-patch",
                "mode": "construction",
                "objects": [*colored_faces, *boundaries],
            },
            {
                "id": "paired-face-checks",
                "mode": "incidence",
                "objects": incidence,
            },
            {
                "id": "boundary-logicals",
                "mode": "logical",
                "objects": logicals,
            },
        ],
    }
    validate_scene(scene)
    return scene


def _lattice(
    faces: list[dict],
    coords: list[list[float]],
    logical: list[int],
) -> dict:
    checks = [
        {"type": pauli, "support": list(face["support"])}
        for pauli in ("X", "Z")
        for face in faces
    ]
    logical_points = [coords[qubit] for qubit in logical]
    return {
        "coords": coords,
        "checks": checks,
        "logicalOperators": [
            {
                "type": pauli,
                "label": f"Left-boundary logical {pauli}",
                "support": list(logical),
                "path": logical_points,
            }
            for pauli in ("X", "Z")
        ],
    }


def _validate_family(
    cm: CheckMatrix,
    incidence: np.ndarray,
    logical: list[int],
    distance: int,
) -> None:
    expected_n = (3 * distance * distance + 1) // 4
    expected_faces = 3 * (distance * distance - 1) // 8
    if cm.n != expected_n:
        raise ValueError("unexpected triangular 6.6.6 qubit count")
    if len(incidence) != expected_faces:
        raise ValueError("unexpected triangular 6.6.6 face count")
    if gf2.rank(incidence) != expected_faces:
        raise ValueError("face incidence rows must be independent")
    if cm.k != 1:
        raise ValueError("three-color triangular boundary must encode one qubit")
    if len(logical) != distance:
        raise ValueError("left-boundary logical support must have weight distance")
    logical_row = np.zeros(cm.n, dtype=np.uint8)
    logical_row[logical] = 1
    if np.any((incidence @ logical_row) % 2):
        raise ValueError("declared boundary logical does not commute with face checks")
    if int(logical_row @ logical_row % 2) != 1:
        raise ValueError("declared logical X and Z representatives must anticommute")


def build(distance: int, boundary: str) -> dict:
    """Return the self-dual CSS patch and its verified boundary geometry."""
    distance = _validate_distance(distance)
    _validate_boundary(boundary)
    sites = site_indices(distance)
    faces = face_data(distance)
    incidence = _incidence_matrix(distance, faces)
    checkmatrix = CheckMatrix.from_css(incidence, incidence)
    checkmatrix.validate()
    logical = logical_support(distance)
    _validate_family(checkmatrix, incidence, logical, distance)
    coords = [_coordinate(index) for index in sites]
    return {
        "checkmatrix": checkmatrix,
        "lattice": _lattice(faces, coords, logical),
        "scene": _scene(distance, faces, coords, logical),
    }
