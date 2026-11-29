from operations import *

def test_1_traductor():
    data = [0,1,-1,0]
    assert traductor_2b3b(data) == data

def test_2_sparse():
    assert sparse_updates([0,1,2], [None,-1,0]) == [0,-1,2]

def test_3_rollback():
    assert rollback([[1],[2]], 0) == [1]

def test_4_crdt():
    assert len(crdt_deltas_merge([[1],[2]])) == 2

def test_5_masks():
    result, conflict = synchronization_masks([[0,1],[2,0]])
    assert result == [2,1] and conflict == False
    result, conflict = synchronization_masks([[1],[2]])
    assert conflict == True

def test_6_incremental():
    assert incremental_computation([5,5], [0,1]) == [5,6]

def test_7_conversion():
    assert conversion_cost([0,1]) > 0

def test_8_semantic():
    assert semantic_loss([0,1,2], [0,1,2]) == 0.0

def test_invalid_trit():
    try:
        adaptive_2b3b_encode([99])
        assert False
    except ValueError:
        assert True

def test_binary_roundtrip():
    data = [0,1,-1]
    assert binary_baseline_decode(binary_baseline_encode(data)) == data

def test_sparse_zero_real():
    assert sparse_updates([0,0,0], [0,0,0]) == [0,0,0]

def test_semantic_length_mismatch():
    assert semantic_loss([0,1], [0,1,2]) == 1.0
