"""Check structural statements that link or describe the published codes."""
import importlib.util
from pathlib import Path

import numpy as np

from qeclib import gf2

CODES = Path(__file__).resolve().parent.parent / "codes"


def _load(entry):
    spec = importlib.util.spec_from_file_location(f"{entry}_structure", CODES / entry / "constructor.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _same_rowspace(a, b):
    return gf2.rank(a) == gf2.rank(b) == gf2.rank(np.vstack([a, b]))


def _product(a, b):
    n = len(a) // 2
    return int(a[:n] @ b[n:] + a[n:] @ b[:n]) % 2


def test_hamming_gauge_out_gives_the_reed_muller_stabilizer():
    witness = _load("quantum_hamming_15_7_3").reed_muller_gauge_out_witness()
    x, z = witness["shared_x_checks"], witness["target_z_checks"]
    assert len(witness["added_z_checks"]) == 6
    assert _same_rowspace(np.vstack([witness["source_z_checks"], witness["added_z_checks"]]), z)
    stab = np.vstack([np.hstack([x, np.zeros_like(x)]), np.hstack([np.zeros_like(z), z])])
    assert _same_rowspace(stab, _load("quantum_reed_muller_15").build()["checkmatrix"].stab)


def test_shor_logicals_are_a_nontrivial_anticommuting_pair():
    shor = _load("shor_nine")
    stab = shor.build()["checkmatrix"].stab
    x, z = (shor.logical_paulis()[name].symplectic() for name in "XZ")
    assert _product(x, z) == 1
    for row in (x, z):
        assert np.count_nonzero(row) == 3
        assert not any(_product(row, s) for s in stab)
        assert not gf2.in_rowspace(row, stab)
