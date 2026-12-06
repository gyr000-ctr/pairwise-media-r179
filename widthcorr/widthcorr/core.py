"""拉宽不是越多越好：相关系数掉到阈值以下就该钳住，否则单声道兼容会崩。

标准中/侧分解：m = (L + R) / 2（中置），s = (L - R) / 2（侧向），重建
L' = m + w*s、R' = m - w*s。于是 width=1 恒等、width=0 折叠为单声道，
width>1 拉宽。输出（能量域）相关系数

    corr(w) = (Σm² - w²Σs²) / (Σm² + w²Σs²)

随 w 单调下降。令 corr(w) = min_corr 解出允许的最大宽度

    w* = sqrt( (Σm² / Σs²) · (1 - min_corr) / (1 + min_corr) )

请求宽度超过 w* 时钳到 w*，保证输出相关度不低于 min_corr。

结构性约束：维护「中/侧两通道缓冲 + 相关度累加器」两张结构，
逐样本两次乘加（m*m、s*s 累加），只在钳制时补一趟重建。
仅使用 Python 标准库。
"""

import math


class WidthCorr:
    """中/侧立体声拉宽，按相关度下限钳制宽度。"""

    def __init__(self, width, min_corr):
        """构造：width 为非负有限数，min_corr 为 (0,1] 内有限数，否则 ValueError。"""
        if not math.isfinite(width) or width < 0.0:
            raise ValueError("width 必须是非负有限数")
        if not math.isfinite(min_corr) or not (0.0 < min_corr <= 1.0):
            raise ValueError("min_corr 必须是 (0, 1] 内的有限数")
        self._width = float(width)
        self._min_corr = float(min_corr)
        # 结构一：中/侧两通道缓冲（最近一次 process 的块）
        self._mid = []
        self._side = []
        # 结构二：相关度累加器 [Σm², Σs²]
        self._acc = [0.0, 0.0]
        self._corr = 1.0
        self._clamp_width = float(width)
        self._clamped = False

    def process(self, left, right):
        """处理一块立体声样本，返回 (左, 右) 两个等长列表。"""
        if len(left) != len(right):
            raise ValueError("left 与 right 长度必须相等")
        if len(left) == 0:
            return [], []

        width = self._width
        min_corr = self._min_corr

        # 第一趟：中/侧缓冲 + 逐样本两次乘加累加
        mid = []
        side = []
        append_m = mid.append
        append_s = side.append
        acc_m = 0.0
        acc_s = 0.0
        half = 0.5
        for l, r in zip(left, right):
            m = (l + r) * half
            s = (l - r) * half
            append_m(m)
            append_s(s)
            acc_m += m * m
            acc_s += s * s

        # NaN/Inf 样本必然污染累加器；有限样本溢出同理按非法输入处理
        if not math.isfinite(acc_m) or not math.isfinite(acc_s):
            raise ValueError("样本必须是有限数，不得包含 NaN 或 Inf")

        # 输入块自身的皮尔逊相关度（width=1 时的输出相关度）
        denom = acc_m + acc_s
        if denom > 0.0:
            corr = (acc_m - acc_s) / denom
            if corr > 1.0:
                corr = 1.0
            elif corr < -1.0:
                corr = -1.0
        else:
            corr = 1.0

        # 求允许的最大宽度 w*，决定是否钳制
        if acc_s > 0.0 and acc_m > 0.0:
            k = (acc_m / acc_s) * ((1.0 - min_corr) / (1.0 + min_corr))
            ceiling = math.sqrt(k)
            if width > ceiling:
                actual = ceiling
                clamped = True
                # 浮点兜底：确保实际宽度下相关度严格不低于 min_corr
                w2 = actual * actual
                if (acc_m - w2 * acc_s) < min_corr * (acc_m + w2 * acc_s):
                    actual *= 1.0 - 1e-12
            else:
                actual = width
                clamped = False
        elif acc_s > 0.0:
            # 只有侧向能量（纯反相）：任何正宽度都不达标，只能收成单声道
            ceiling = 0.0
            actual = 0.0
            clamped = width > 0.0
        else:
            # 无侧向能量（单声道/静音）：宽度不受约束
            ceiling = width
            actual = width
            clamped = False

        # 第二趟：用实际宽度重建左右声道
        out_l = []
        out_r = []
        append_l = out_l.append
        append_r = out_r.append
        for m, s in zip(mid, side):
            ws = actual * s
            append_l(m + ws)
            append_r(m - ws)

        self._mid = mid
        self._side = side
        self._acc = [acc_m, acc_s]
        self._corr = corr
        self._clamp_width = ceiling
        self._clamped = clamped
        return out_l, out_r

    def correlation(self):
        """最近一次处理块的输入相关度，范围 [-1, 1]；未处理时为 1.0。"""
        return self._corr

    def clamp_width(self):
        """当前块允许的最大宽度；无侧向能量时不受约束，返回配置宽度。"""
        return self._clamp_width

    def clamped(self):
        """本次 process 是否实际触发了钳制。"""
        return self._clamped
