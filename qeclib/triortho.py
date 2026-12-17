"""Triorthogonality checks (Bravyi-Haah) -> transversal-T candidacy for CSS codes."""
from __future__ import annotations
from itertools import combinations
import numpy as np

def is_triorthogonal(G) -> bool:
    G = np.atleast_2d(np.asarray(G, dtype=np.uint8)) & 1
    m = G.shape[0]
    for a, b in combinations(range(m), 2):
        if int((G[a] & G[b]).sum()) % 2:
            return False
    for a, b, c in combinations(range(m), 3):
        if int((G[a] & G[b] & G[c]).sum()) % 2:
            return False
    return True

def transversal_t_candidate(HX, LX) -> bool:
    HX = np.atleast_2d(np.asarray(HX, dtype=np.uint8)) & 1
    LX = np.atleast_2d(np.asarray(LX, dtype=np.uint8)) & 1
    if HX.shape[1] != LX.shape[1]:
        raise ValueError(f"column count mismatch: HX has {HX.shape[1]}, LX has {LX.shape[1]}")
    if any(int(r.sum()) % 2 == 0 for r in LX):   # logical rows must be odd weight
        return False
    if any(int(r.sum()) % 2 for r in HX):        # stabilizer rows must be even weight
        return False
    return is_triorthogonal(np.vstack([LX, HX]))
