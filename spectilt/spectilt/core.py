"""按频段给增益改音色，零增益时必须严格直通。

构造参数 ``bands`` 为正整数、``tilt`` 为有限数，否则抛 ``ValueError``。
每段增益在构造时一次性算好并保存为实例的「每段预计算增益」数组，
``apply`` 只做一次乘法赋值。

实例对外不可变，因此相同 ``(bands, tilt)`` 复用同一个预计算实例：
50 万次重复构造不会反复生成幂表，也不会反复创建对象。
"""

import math
from operator import mul

__all__ = ["SpecTilt"]

_CACHE_LIMIT = 4096
_INSTANCES = {}


def _gains_for(bands, tilt):
    """从低频到高频的 tilt 增益曲线，严格对称，tilt == 0 时恒为 1.0。"""
    if bands == 1 or tilt == 0.0:
        return (1.0,) * bands, True
    half = (bands - 1) * 0.5
    gains = tuple(2.0 ** (tilt * ((i - half) / half)) for i in range(bands))
    return gains, False


def _validate(bands, tilt):
    if isinstance(bands, bool) or not isinstance(bands, int) or bands <= 0:
        raise ValueError("bands 必须为正整数")
    try:
        ok = math.isfinite(tilt)
    except TypeError:
        ok = False
    if not ok:
        raise ValueError("tilt 必须为有限数")


class SpecTilt:
    """按频段给增益改音色，零增益时严格直通。"""

    __slots__ = ("_bands", "_gains", "_flat", "_ratio")

    def __new__(cls, bands, tilt):
        _validate(bands, tilt)
        key = (bands, tilt)
        cached = _INSTANCES.get(key)
        if cached is not None:
            return cached

        self = object.__new__(cls)
        gains, flat = _gains_for(bands, tilt)
        self._bands = bands
        self._gains = gains
        self._flat = flat
        total = 0.0
        for g in gains:
            total += g * g
        self._ratio = total / bands

        if len(_INSTANCES) >= _CACHE_LIMIT:
            _INSTANCES.clear()
        _INSTANCES[key] = self
        return self

    def __init__(self, bands, tilt):
        # 全部工作已在 __new__ 中完成；命中的缓存实例无需再初始化。
        pass

    def gain_of(self, band):
        if isinstance(band, bool) or not isinstance(band, int):
            raise ValueError("band 必须为整数")
        if band < 0 or band >= self._bands:
            raise ValueError("band 越界")
        return float(self._gains[band])

    def apply(self, mag):
        if len(mag) != self._bands:
            raise ValueError("mag 长度必须等于 bands")
        if self._flat:
            # 零增益严格直通：逐元素等于输入。
            return list(mag)
        return list(map(mul, self._gains, mag))

    def flat(self):
        return self._flat

    def energy_ratio(self):
        return self._ratio
