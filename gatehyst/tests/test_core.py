import math

import pytest

import gatehyst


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


def _g():
    return gatehyst.GateHyst(0.5, 0.2, 2.0)

CASES = [
    ("process_list", lambda: isinstance(_g().process([1.0, 1.0]), list)),
    ("process_len", lambda: len(_g().process([1.0, 1.0, 1.0])) == 3),
    ("loud_opens", lambda: (_g().process([0.9] * 8), _g().open_gate())[1] is True),
    ("quiet_closed", lambda: (_g().process([0.01] * 8), _g().open_gate())[1] is False),
    ("hysteresis_value", lambda: abs(_g().hysteresis() - 0.3) < 1e-9),
    ("band_keeps_open", lambda: (_g().process([0.9] * 4), _g().process([0.4] * 4), _g().open_gate())[2] is True),
    ("close_below", lambda: (_g().process([0.9] * 4), _g().process([0.1] * 4), _g().open_gate())[2] is False),
    ("gain_range", lambda: (_g().process([0.9] * 4), 0.0 < _g().gain() <= 1.0)[1]),
    ("bounded", lambda: all(abs(v) <= 1.0 + 1e-9 for v in _g().process([1.0] * 16))),
    ("bad_order", lambda: (_g().gain(), _raises(lambda: gatehyst.GateHyst(0.2, 0.5, 2.0)))[1]),
    ("bad_ratio", lambda: (_g().gain(), _raises(lambda: gatehyst.GateHyst(0.5, 0.2, 0.5)))[1]),
    ("nan_input", lambda: (_g().process([1.0]), _raises(lambda: _g().process([float('nan')])))[1]),
    ("empty_block", lambda: (_g().process([1.0]), _g().process([]) == [])[1]),
    ("deterministic", lambda: (_g().process([1.0]) == _g().process([1.0]))),
    ("perf_1m", lambda: _under(lambda: _g().process([0.4] * 1000000), 0.3)),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
