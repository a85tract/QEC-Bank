import numpy as np
from qeclib.pauli import Pauli

def test_roundtrip_str():
    p = Pauli.from_str("XZ_Y")
    assert p.to_str() == "XZ_Y"
    assert p.n == 4 and p.weight() == 3

def test_symplectic_roundtrip():
    p = Pauli.from_str("XZY_")
    row = p.symplectic()
    assert np.array_equal(row, np.array([1,0,1,0, 0,1,1,0], dtype=np.uint8))
    assert Pauli.from_symplectic(row).to_str() == "XZY_"

def test_commutes():
    assert not Pauli.from_str("X").commutes(Pauli.from_str("Z"))
    assert Pauli.from_str("XX").commutes(Pauli.from_str("ZZ"))
    assert Pauli.from_str("XZZX_").commutes(Pauli.from_str("_XZZX"))

def test_mul_signfree():
    assert (Pauli.from_str("X_") * Pauli.from_str("Z_")).to_str() == "Y_"
    assert (Pauli.from_str("Y") * Pauli.from_str("Y")).to_str() == "_"

def test_length_mismatch_raises():
    import pytest
    with pytest.raises(ValueError, match="length mismatch"):
        Pauli.from_str("X").commutes(Pauli.from_str("XX"))
    with pytest.raises(ValueError, match="length mismatch"):
        Pauli.from_str("X") * Pauli.from_str("XX")
