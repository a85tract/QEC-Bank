import numpy as np
from qeclib.triortho import is_triorthogonal, transversal_t_candidate

def rm15_hx_lx():
    """[[15,1,3]] quantum Reed-Muller: qubits = nonzero points of F_2^4.
    X-stabilizers = coordinate indicator rows (weight 8); logical X = all-ones."""
    pts = [tuple((v >> i) & 1 for i in range(4)) for v in range(1, 16)]
    HX = np.array([[p[i] for p in pts] for i in range(4)], dtype=np.uint8)
    LX = np.ones((1, 15), dtype=np.uint8)
    return HX, LX

STEANE_HX = np.array([[0,0,0,1,1,1,1],[0,1,1,0,0,1,1],[1,0,1,0,1,0,1]], dtype=np.uint8)
STEANE_LX = np.ones((1, 7), dtype=np.uint8)

def test_rm15_is_t_candidate():
    HX, LX = rm15_hx_lx()
    assert transversal_t_candidate(HX, LX)

def test_steane_is_not_t_candidate():
    assert not transversal_t_candidate(STEANE_HX, STEANE_LX)

def test_is_triorthogonal_small():
    assert is_triorthogonal(np.array([[1,1,0,0],[0,0,1,1]], dtype=np.uint8))
    assert not is_triorthogonal(np.array([[1,1,1,0],[1,0,0,0]], dtype=np.uint8))  # pair overlap weight 1, odd

def test_shape_mismatch_rejected():
    import pytest
    with pytest.raises(ValueError, match="column"):
        transversal_t_candidate(np.ones((1, 4), dtype=np.uint8), np.ones((1, 5), dtype=np.uint8))
