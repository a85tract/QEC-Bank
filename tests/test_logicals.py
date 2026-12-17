from itertools import combinations
from qeclib.checkmatrix import CheckMatrix
from qeclib.logicals import logical_basis
from qeclib.pauli import Pauli

STEANE = ["___XXXX", "_XX__XX", "X_X_X_X", "___ZZZZ", "_ZZ__ZZ", "Z_Z_Z_Z"]
FIVE = ["XZZX_", "_XZZX", "X_XZZ", "ZX_XZ"]

def _check_pairs(cm, pairs):
    stabs = [Pauli.from_symplectic(r) for r in cm.stab]
    assert len(pairs) == cm.k
    for lx, lz in pairs:
        assert not lx.commutes(lz)
        for s in stabs:
            assert lx.commutes(s) and lz.commutes(s)
    for (a, _), (b, _) in combinations(pairs, 2):
        assert a.commutes(b)

def test_steane_logicals():
    cm = CheckMatrix.from_paulis(STEANE)
    _check_pairs(cm, logical_basis(cm))

def test_five_logicals():
    cm = CheckMatrix.from_paulis(FIVE)
    _check_pairs(cm, logical_basis(cm))

def test_four_two_two_logicals_k2():
    cm = CheckMatrix.from_paulis(["XXXX", "ZZZZ"])
    _check_pairs(cm, logical_basis(cm))
