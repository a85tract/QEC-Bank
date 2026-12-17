import numpy as np
from qeclib import gf2

def test_rank_identity():
    assert gf2.rank(np.eye(4, dtype=np.uint8)) == 4

def test_rank_dependent_rows():
    A = np.array([[1,1,0],[0,1,1],[1,0,1]], dtype=np.uint8)  # row3 = row1+row2
    assert gf2.rank(A) == 2

def test_nullspace_orthogonal():
    A = np.array([[1,1,0],[0,1,1]], dtype=np.uint8)
    N = gf2.nullspace(A)
    assert N.shape == (1, 3)
    assert not np.any((A @ N.T) % 2)

def test_nullspace_full_rank_square_is_empty():
    N = gf2.nullspace(np.eye(3, dtype=np.uint8))
    assert N.shape == (0, 3)

def test_in_rowspace():
    A = np.array([[1,1,0],[0,1,1]], dtype=np.uint8)
    assert gf2.in_rowspace([1,0,1], A)      # sum of the rows
    assert not gf2.in_rowspace([1,0,0], A)

def test_rref_reduces():
    A = np.array([[1,1,1],[1,1,0]], dtype=np.uint8)
    R, piv = gf2.rref(A)
    assert piv == [0, 2]
    assert np.array_equal(R, np.array([[1,1,0],[0,0,1]], dtype=np.uint8))

def test_degenerate_shapes():
    empty_rows = np.zeros((0, 3), dtype=np.uint8)
    assert gf2.rank(empty_rows) == 0
    assert gf2.nullspace(empty_rows).shape == (3, 3)   # everything is in the nullspace
    assert gf2.in_rowspace([0, 0, 0], empty_rows)
    assert not gf2.in_rowspace([1, 0, 0], empty_rows)
