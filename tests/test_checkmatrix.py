import numpy as np
import pytest
from qeclib.checkmatrix import CheckMatrix

FIVE = ["XZZX_", "_XZZX", "X_XZZ", "ZX_XZ"]
STEANE_X = ["___XXXX", "_XX__XX", "X_X_X_X"]
STEANE_Z = [s.replace("X", "Z") for s in STEANE_X]

def test_five_one_three_params():
    cm = CheckMatrix.from_paulis(FIVE)
    cm.validate()
    assert cm.n == 5 and cm.k == 1
    assert not cm.is_css()

def test_steane_css():
    cm = CheckMatrix.from_paulis(STEANE_X + STEANE_Z)
    cm.validate()
    assert cm.n == 7 and cm.k == 1 and cm.is_css()
    HX, HZ = cm.to_css()
    assert HX.shape == (3, 7) and HZ.shape == (3, 7)
    assert not np.any((HX @ HZ.T) % 2)

def test_from_css_roundtrip():
    cm = CheckMatrix.from_paulis(STEANE_X + STEANE_Z)
    HX, HZ = cm.to_css()
    cm2 = CheckMatrix.from_css(HX, HZ)
    assert cm2.k == 1 and cm2.is_css()

def test_noncommuting_raises():
    with pytest.raises(ValueError):
        CheckMatrix.from_paulis(["XX", "ZI"]).validate()

def test_bacon_shor_4_subsystem_k():
    stab = ["XXXX", "ZZZZ"]
    gauge = ["XX__", "__XX", "Z_Z_", "_Z_Z"]
    cm = CheckMatrix.from_paulis(stab, gauge=gauge)
    cm.validate()
    assert cm.k == 1
