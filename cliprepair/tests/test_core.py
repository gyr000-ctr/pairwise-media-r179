import math

import pytest

import cliprepair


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


CLIP = [0.1, 0.6, 1.0, 1.0, 1.0, 0.6, 0.1]


def _c():
    return cliprepair.ClipRepair(3, 1.0)

CASES = [
    ("repair_list", lambda: isinstance(_c().repair(CLIP), list)),
    ("repair_len", lambda: (_c().repair(CLIP), len(_c().repair(CLIP)))[1] == 7),
    ("peaks_count", lambda: (_c().repair(CLIP), len(_c().peaks()))[1] == 1),
    ("peak_above", lambda: (_c().repair(CLIP), _c().peaks()[0] >= 1.0)[1]),
    ("untouched", lambda: all(abs(a - b) < 1e-12 for a, b in zip(_c().repair([0.1, 0.2, 0.3]), [0.1, 0.2, 0.3]))),
    ("residual_nonneg", lambda: (_c().repair(CLIP), _c().residual())[1] >= 0.0),
    ("count_one", lambda: (_c().repair(CLIP), _c().count())[1] == 1),
    ("no_clip", lambda: (_c().repair([0.1, 0.2, 0.3]), _c().peaks())[1] == []),
    ("edge_clip", lambda: (_c().repair(CLIP), _raises(lambda: _c().repair([1.0, 1.0, 0.5])))[1]),
    ("bad_plateau", lambda: (_c().repair(CLIP), _raises(lambda: cliprepair.ClipRepair(1, 1.0)))[1]),
    ("bad_ceiling", lambda: (_c().repair(CLIP), _raises(lambda: cliprepair.ClipRepair(3, 0.0)))[1]),
    ("nan_input", lambda: (_c().repair(CLIP), _raises(lambda: _c().repair([float('nan')])))[1]),
    ("empty", lambda: _c().repair([]) == []),
    ("deterministic", lambda: (_c().repair(CLIP) == _c().repair(CLIP))),
    ("perf_1m", lambda: _under(lambda: _c().repair([0.1] * 1000000), 0.3)),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
