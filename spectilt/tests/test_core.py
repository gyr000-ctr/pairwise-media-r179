import math

import pytest

import spectilt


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


def _s():
    return spectilt.SpecTilt(8, 0.0)

CASES = [
    ("gain_float", lambda: isinstance(_s().gain_of(0), float)),
    ("gain_positive", lambda: _s().gain_of(3) > 0.0),
    ("flat_true", lambda: _s().flat() is True),
    ("flat_gain_one", lambda: abs(_s().gain_of(0) - 1.0) < 1e-9),
    ("apply_list", lambda: isinstance(_s().apply([1.0] * 8), list)),
    ("apply_len", lambda: len(_s().apply([1.0] * 8)) == 8),
    ("apply_identity", lambda: all(abs(a - b) < 1e-12 for a, b in zip(_s().apply([1.0] * 8), [1.0] * 8))),
    ("energy_one", lambda: abs(_s().energy_ratio() - 1.0) < 1e-9),
    ("not_flat", lambda: spectilt.SpecTilt(8, 1.0).flat() is False),
    ("bad_bands", lambda: (_s().gain_of(0), _raises(lambda: spectilt.SpecTilt(0, 0.0)))[1]),
    ("bad_band", lambda: (_s().gain_of(0), _raises(lambda: _s().gain_of(99)))[1]),
    ("wrong_len", lambda: (_s().apply([1.0] * 8), _raises(lambda: _s().apply([1.0] * 4)))[1]),
    ("nan_tilt", lambda: (_s().gain_of(0), _raises(lambda: spectilt.SpecTilt(8, float('nan'))))[1]),
    ("deterministic", lambda: (_s().apply([1.0] * 8) == _s().apply([1.0] * 8))),
    ("perf_500k", lambda: _under(lambda: [_s().apply([1.0] * 8) for _ in range(500000)], 0.25)),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
