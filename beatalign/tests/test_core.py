import math

import pytest

import beatalign


def _raises(fn):
    try:
        fn()
    except Exception:
        return True
    return False


def _under(fn, limit):
    import time
    t0 = time.perf_counter()
    fn()
    return (time.perf_counter() - t0) <= limit


A = [0.0, 0.5, 1.0, 1.5]
B = [0.0, 0.6, 1.1, 1.7]


def _b():
    return beatalign.BeatAlign(2)

CASES = [
    ("align_list", lambda: isinstance(_b().align(A, B), list)),
    ("align_covered", lambda: (_b().align(A, B), len(_b().align(A, B)) >= 4)[1]),
    ("cost_nonneg", lambda: (_b().align(A, B), _b().cost())[1] >= 0.0),
    ("path_len_match", lambda: (_b().align(A, B), _b().path_len() == len(_b().align(A, B)))[1]),
    ("shift_int", lambda: (_b().align(A, B), isinstance(_b().shift_at(0), int))[1]),
    ("shift_bound", lambda: (_b().align(A, B), abs(_b().shift_at(0)) <= 2)[1]),
    ("identical_zero", lambda: (_b().align(A, A), _b().cost())[1] < 1e-9),
    ("monotone_path", lambda: (_b().align(A, B), all(p[0] <= q[0] and p[1] <= q[1] for p, q in zip(_b().align(A, B), _b().align(A, B)[1:])))[1]),
    ("empty_seq", lambda: (_b().align(A, B), _raises(lambda: _b().align([], B)))[1]),
    ("not_increasing", lambda: (_b().align(A, B), _raises(lambda: _b().align([1.0, 0.5], B)))[1]),
    ("bad_shift", lambda: (_b().align(A, B), _raises(lambda: beatalign.BeatAlign(-1)))[1]),
    ("nan_time", lambda: (_b().align(A, B), _raises(lambda: _b().align([float('nan')], B)))[1]),
    ("before_align", lambda: (_b().align(A, B), _raises(lambda: beatalign.BeatAlign(2).cost()))[1]),
    ("deterministic", lambda: (_b().align(A, B) == _b().align(A, B))),
    ("perf_2k", lambda: _under(lambda: _b().align([i * 0.5 for i in range(2000)], [i * 0.51 for i in range(2000)]), 0.3)),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
