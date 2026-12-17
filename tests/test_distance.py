import numpy as np
import pytest

from qeclib import gf2
from qeclib.checkmatrix import CheckMatrix
from qeclib.distance import exact_distance, random_upper_bound, DistanceUnverifiable
from qeclib.pauli import Pauli

FIVE = ["XZZX_", "_XZZX", "X_XZZ", "ZX_XZ"]
STEANE = ["___XXXX", "_XX__XX", "X_X_X_X", "___ZZZZ", "_ZZ__ZZ", "Z_Z_Z_Z"]
FOUR22 = ["XXXX", "ZZZZ"]

def test_exact_five():
    d, method = exact_distance(CheckMatrix.from_paulis(FIVE))
    assert d == 3 and method == "exact-pauli-enum"

def test_exact_steane():
    d, method = exact_distance(CheckMatrix.from_paulis(STEANE))
    assert d == 3 and method == "exact-css-enum"

def test_exact_four22():
    d, _ = exact_distance(CheckMatrix.from_paulis(FOUR22))
    assert d == 2

def test_exact_unverifiable_noncss_large():
    # 13 qubits, non-CSS row -> generic path refuses
    stabs = ["XZ" + "_" * 11]
    with pytest.raises(DistanceUnverifiable):
        exact_distance(CheckMatrix.from_paulis(stabs))

def test_random_ub_steane():
    r = random_upper_bound(CheckMatrix.from_paulis(STEANE), iters=2000, seed=1)
    assert r["value"] == 3
    assert r["method"] == "rand-lowweight-v1" and r["seed"] == 1

def test_random_ub_is_true_upper_bound():
    r = random_upper_bound(CheckMatrix.from_paulis(FOUR22), iters=500, seed=0)
    assert r["value"] >= 2  # cannot beat the true distance

def test_random_ub_noncss_quality_regression_reaches_three_in_one_trial():
    r = random_upper_bound(CheckMatrix.from_paulis(FIVE), iters=1, seed=5)
    assert r["value"] == 3
    assert r["method"] == "rand-noncss-logical-coset-v2"


def test_random_ub_noncss_returns_replayable_logical_witness():
    cm = CheckMatrix.from_paulis(FIVE)
    result = random_upper_bound(cm, iters=7, seed=11)

    assert result == random_upper_bound(cm, iters=7, seed=11)
    assert result["method_metadata"] == {
        "guarantee": "logical-witness-upper-bound-only",
        "optimality": "not-certified",
        "logical_sampling": "basis-warm-start-then-uniform-nonzero-v1",
        "coset_sampling": "uniform-stabilizer-offset-v1",
        "reduction": "rref-steepest-descent-v1",
        "rng": "numpy-pcg64",
    }
    assert result["witness"]["format"] == "sign-free-pauli-v1"

    witness = Pauli.from_str(result["witness"]["pauli"])
    vector = witness.symplectic()
    n = cm.n
    commutation = np.hstack([cm.stab[:, n:], cm.stab[:, :n]])
    assert witness.weight() == result["value"]
    assert not np.any((commutation @ vector) % 2)
    assert not gf2.in_rowspace(vector, cm.stab)


def test_random_ub_noncss_is_generator_presentation_invariant():
    original = CheckMatrix.from_paulis(FIVE)
    rows = [Pauli.from_str(row) for row in FIVE]
    reordered_with_redundancy = [
        rows[2].to_str(),
        rows[0].to_str(),
        (rows[0] * rows[1]).to_str(),
        rows[3].to_str(),
        rows[1].to_str(),
    ]
    equivalent = CheckMatrix.from_paulis(reordered_with_redundancy)

    assert random_upper_bound(original, iters=9, seed=23) == random_upper_bound(
        equivalent, iters=9, seed=23
    )


def test_random_ub_rejects_empty_budget():
    with pytest.raises(ValueError, match="iters must be at least 1"):
        random_upper_bound(CheckMatrix.from_paulis(FIVE), iters=0, seed=0)


def test_random_ub_noncss_reports_no_logical_qubits():
    with pytest.raises(DistanceUnverifiable, match="encodes no logical qubits"):
        random_upper_bound(CheckMatrix.from_paulis(["Y"]), iters=1, seed=0)
