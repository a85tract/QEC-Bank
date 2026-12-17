import pytest
from qeclib.checkmatrix import CheckMatrix
from qeclib.pauli import Pauli
from qeclib.schedule import Schedule, ISGTracker, evolve, periodic_rank, dynamic_k

STEANE = ["___XXXX", "_XX__XX", "X_X_X_X", "___ZZZZ", "_ZZ__ZZ", "Z_Z_Z_Z"]

def test_static_steane_isg():
    cm = CheckMatrix.from_paulis(STEANE)
    sched = Schedule.static_from_checkmatrix(cm)
    sched.validate()
    assert evolve(sched, cycles=2) == [6, 6]
    assert dynamic_k(sched) == 1

def test_toy_floquet_x_z_replace():
    # 2 qubits, alternate measuring X on qubit 0 then Z on qubit 0: ISG rank stays 1, one dynamical qubit.
    sched = Schedule(2, [[Pauli.from_str("X_")], [Pauli.from_str("Z_")]])
    sched.validate()
    assert evolve(sched, cycles=3) == [1, 1, 1, 1, 1, 1]
    assert periodic_rank(sched) == 1
    assert dynamic_k(sched) == 1

def test_tracker_measure_replaces_anticommuting():
    t = ISGTracker(1)
    t.measure(Pauli.from_str("X"))
    assert t.rank() == 1
    t.measure(Pauli.from_str("Z"))   # anticommutes: replaces
    assert t.rank() == 1

def test_noncommuting_round_raises():
    with pytest.raises(ValueError):
        Schedule(1, [[Pauli.from_str("X"), Pauli.from_str("Z")]]).validate()
