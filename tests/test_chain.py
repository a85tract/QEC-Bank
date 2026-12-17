import numpy as np
import pytest
from qeclib.chain import ChainComplex

def toric_boundaries(L):
    """Toric-code chain complex on an L×L torus. Edge idx: h(i,j)=i*L+j, v(i,j)=L*L+i*L+j."""
    n_v, n_e, n_f = L * L, 2 * L * L, L * L
    d1 = np.zeros((n_v, n_e), dtype=np.uint8)
    d2 = np.zeros((n_e, n_f), dtype=np.uint8)
    for i in range(L):
        for j in range(L):
            h, v, f = i * L + j, L * L + i * L + j, i * L + j
            d1[i * L + j, h] ^= 1; d1[i * L + (j + 1) % L, h] ^= 1
            d1[i * L + j, v] ^= 1; d1[((i + 1) % L) * L + j, v] ^= 1
            d2[i * L + j, f] ^= 1; d2[((i + 1) % L) * L + j, f] ^= 1
            d2[L * L + i * L + j, f] ^= 1; d2[L * L + i * L + (j + 1) % L, f] ^= 1
    return d1, d2

def test_toric_L2_homology():
    cc = ChainComplex(*toric_boundaries(2))
    cc.validate()
    assert cc.n == 8
    assert cc.homology_dim() == 2

def test_toric_L3_to_checkmatrix():
    cc = ChainComplex(*toric_boundaries(3))
    cm = cc.to_checkmatrix()
    cm.validate()
    assert cm.n == 18 and cm.k == 2 and cm.is_css()
    assert cm.k == cc.homology_dim()

def test_bad_complex_raises():
    d1 = np.array([[1, 1]], dtype=np.uint8)     # 1 vertex? (1x2)
    d2 = np.array([[1], [0]], dtype=np.uint8)   # d1@d2 = [1] != 0
    with pytest.raises(ValueError):
        ChainComplex(d1, d2).validate()

def test_one_dimensional_input_rejected():
    with pytest.raises(ValueError, match="2-D"):
        ChainComplex(np.array([1, 1], dtype=np.uint8), np.zeros((2, 1), dtype=np.uint8))
