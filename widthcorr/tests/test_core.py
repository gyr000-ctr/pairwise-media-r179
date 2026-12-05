import math

import pytest

import widthcorr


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


def _w():
    return widthcorr.WidthCorr(2.0, 0.5)

CASES = [
    ("process_tuple", lambda: isinstance(_w().process([1.0, 2.0], [1.0, 2.0]), tuple)),
    ("process_len", lambda: (_w().process([1.0, 2.0], [1.0, 2.0]), len(_w().process([1.0, 2.0], [1.0, 2.0])[0]))[1] == 2),
    ("corr_range", lambda: (_w().process([1.0, 3.0], [3.0, 1.0]), -1.0 - 1e-9 <= _w().correlation() <= 1.0 + 1e-9)[1]),
    ("identical_corr", lambda: (_w().process([1.0, 1.0], [1.0, 1.0]), abs(_w().correlation() - 1.0) < 1e-6)[1]),
    ("clamp_value", lambda: (_w().process([1.0, 3.0], [3.0, 1.0]), _w().clamp_width())[1] >= 0.0),
    ("clamped_bool", lambda: (_w().process([1.0, 3.0], [3.0, 1.0]), isinstance(_w().clamped(), bool))[1]),
    ("anti_phase_clamped", lambda: (lambda x: (x.process([1.0, 1.0], [-1.0, -1.0]), x.clamped())[1])(widthcorr.WidthCorr(9.0, 0.99))),
    ("zero_width_mono", lambda: (lambda x: x.process([1.0, 3.0], [3.0, 1.0])[0] == x.process([1.0, 3.0], [3.0, 1.0])[1])(widthcorr.WidthCorr(0.0, 0.5))),
    ("bad_width", lambda: (_w().correlation(), _raises(lambda: widthcorr.WidthCorr(-1.0, 0.5)))[1]),
    ("bad_corr", lambda: (_w().correlation(), _raises(lambda: widthcorr.WidthCorr(1.0, 1.5)))[1]),
    ("len_mismatch", lambda: (_w().process([1.0], [1.0]), _raises(lambda: _w().process([1.0] * 2, [1.0])))[1]),
    ("nan_input", lambda: (_w().process([1.0], [1.0]), _raises(lambda: _w().process([float('nan')], [1.0])))[1]),
    ("empty", lambda: (_w().process([1.0], [1.0]), _w().process([], []) == ([], []))[1]),
    ("deterministic", lambda: (_w().process([1.0], [1.0]) == _w().process([1.0], [1.0]))),
    ("perf_1m", lambda: _under(lambda: _w().process([0.5] * 1000000, [0.3] * 1000000), 0.25)),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
