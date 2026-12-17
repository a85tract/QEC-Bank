"""Rebuild every recorded instance under codes/ and recompute its verified claims."""
import importlib.util
from pathlib import Path

import pytest
import yaml

from qeclib.distance import exact_distance

CODES = Path(__file__).resolve().parent.parent / "codes"
MAX_N_FOR_DISTANCE = 40  # exhaustive distance search; larger instances are skipped


def _instances():
    for path in sorted(CODES.glob("*/instances.yaml")):
        for inst in yaml.safe_load(path.read_text()):
            yield pytest.param(path.parent, inst, id=f"{path.parent.name}:{inst['label']}")


def _build(entry, params):
    spec = importlib.util.spec_from_file_location(f"{entry.name}_constructor", entry / "constructor.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.build(**params)["checkmatrix"]


@pytest.mark.parametrize("entry, inst", list(_instances()))
def test_verified_claims_recompute(entry, inst):
    cm = _build(entry, inst.get("params") or {})
    verified = {c["property"]: c for c in inst["claims"] if c["origin"]["kind"] == "verified"}
    for prop in ("n", "k"):
        if prop in verified:
            assert getattr(cm, prop) == verified[prop]["value"]
    d = verified.get("d")
    if d and "exact" in d and cm.n <= MAX_N_FOR_DISTANCE:
        assert exact_distance(cm)[0] == d["exact"]
