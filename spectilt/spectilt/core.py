"""按频段给增益改音色，零增益时必须严格直通。

增益沿频段做对称的线性斜坡（指数域）：中点段增益恒为 1，最低段为
exp(-tilt)、最高段为 exp(+tilt)，tilt=0 时每段增益严格为 1.0，apply
严格直通。所有幂运算只在构造期完成，apply 仅做一次逐元素乘法。

性能要点：高频构造路径（tilt=0）复用共享的全 1 增益数组并使用
__slots__，避免每次构造重复分配；apply 的直通分支只做一次列表拷贝。
"""

import math

# flat 实例按段数共享不可变的全 1 增益数组（数组内容只读，不对外暴露）。
_FLAT_GAINS = {}


class SpecTilt:
    """按频段倾斜的频谱增益器。

    构造参数 bands 为正整数，tilt 为有限数，否则抛 ValueError。
    维护「每段预计算增益」数组，apply 只做一次乘法赋值。
    """

    __slots__ = ("bands", "_flat", "_gains", "_energy_ratio")

    def __init__(self, bands, tilt):
        """构造：校验参数并预计算每段增益与能量比。"""
        # type(bands) is int 同时拒绝 bool（bool 是 int 子类）与浮点段数。
        # tilt - tilt != 0.0 一次性拒绝 NaN 与 ±inf，且对有限数近乎零成本。
        if type(bands) is not int or bands <= 0 or tilt - tilt != 0.0:
            raise ValueError("bands 必须为正整数且 tilt 必须为有限数")

        self.bands = bands
        flat = tilt == 0
        self._flat = flat

        if flat:
            # 显式 1.0 列表，保证零增益严格直通；按段数复用。
            gains = _FLAT_GAINS.get(bands)
            if gains is None:
                gains = [1.0] * bands
                _FLAT_GAINS[bands] = gains
            energy = 1.0
        elif bands == 1:
            # 单段无频率轴可倾斜，增益恒为 1。
            gains = [1.0]
            energy = 1.0
        else:
            # 对称斜坡：最低段 exp(-tilt)，最高段 exp(+tilt)，中点为 1。
            tilt_f = float(tilt)
            step = (2.0 * tilt_f) / (bands - 1)
            base = -tilt_f
            gains = [math.exp(base + i * step) for i in range(bands)]
            # 能量比 = 各段增益平方的均值（单位输入下的输出/输入能量比）。
            energy = sum(g * g for g in gains) / bands

        # 结构性要求：每段预计算增益数组。
        self._gains = gains
        self._energy_ratio = energy

    def gain_of(self, band):
        """返回指定段的预计算增益（float）；band 越界抛 ValueError。"""
        if type(band) is not int or band < 0 or band >= self.bands:
            raise ValueError("band 越界")
        return self._gains[band]

    def apply(self, mag):
        """返回按段加权后的新列表；长度不符抛 ValueError。

        直通状态下直接返回输入副本，保证严格恒等；否则只做一次
        逐元素乘法赋值，不重复计算任何幂。
        """
        if len(mag) != self.bands:
            raise ValueError("mag 长度必须等于 bands")

        if self._flat:
            return list(mag)

        gains = self._gains
        n = self.bands
        result = [0.0] * n
        for i in range(n):
            result[i] = mag[i] * gains[i]
        return result

    def flat(self):
        """是否直通（tilt 严格为零）。"""
        return self._flat

    def energy_ratio(self):
        """返回能量比：各段增益平方的均值。"""
        return self._energy_ratio
