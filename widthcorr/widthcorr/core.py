"""拉宽不是越多越好：相关系数掉到阈值以下就该钳住，否则单声道兼容会崩。

中/侧（mid/side）分解：
    m = (L + R) / 2          s = (L - R) / 2
按宽度 w 重建：
    L' = m + w * s           R' = m - w * s
输出左右声道的（零均值能量型）相关系数：
    rho(w) = (E_m - w^2 * E_s) / (E_m + w^2 * E_s)
其中 E_m = sum(m^2)、E_s = sum(s^2)，均由逐样本乘加累加得到。
令 rho(w) >= min_corr 解出当前允许的最大宽度：
    w_max = sqrt((1 - min_corr) / (1 + min_corr) * E_m / E_s)
请求宽度超过 w_max 时钳制到 w_max，保证单声道兼容（相关度不越界）。

仅使用 Python 标准库。
"""

import math


class WidthCorr:
    """相关度约束下的立体声宽度处理器。

    维护两张结构：
      1. 中/侧两通道缓冲 ``_mid_buf`` / ``_side_buf``（与输入等长）；
      2. 相关度累加器 ``_mid_energy`` / ``_side_energy``（逐样本两次乘加）。
    """

    def __init__(self, width, min_corr):
        # width：非负有限数
        if not isinstance(width, (int, float)) or not math.isfinite(width) or width < 0:
            raise ValueError("width 必须为非负有限数")
        # min_corr：(0, 1] 内有限数
        if (
            not isinstance(min_corr, (int, float))
            or not math.isfinite(min_corr)
            or not (0.0 < min_corr <= 1.0)
        ):
            raise ValueError("min_corr 必须为 (0, 1] 内的有限数")

        self._width = float(width)
        self._min_corr = float(min_corr)
        # 钳制公式中的阈值常量（与数据无关，构造时预算一次）
        self._k = (1.0 - self._min_corr) / (1.0 + self._min_corr)

        # 结构一：中/侧两通道缓冲
        self._mid_buf = []
        self._side_buf = []
        # 结构二：相关度累加器（中、侧能量）
        self._mid_energy = 0.0
        self._side_energy = 0.0

        self._applied_width = 0.0
        self._max_width = math.inf
        self._clamped = False
        self._correlation = 1.0

    def process(self, left, right):
        """处理一对等长声道，返回 (左, 右)；空输入返回空对且不改状态。

        样本含 NaN 或 inf 等非有限值时抛 ValueError，并将状态复位为初态。
        """
        if len(left) != len(right):
            raise ValueError("left 与 right 长度必须相等")

        n = len(left)
        if n == 0:
            return [], []

        # 每个 process 调用独立反映本次数据
        mid = []
        side = []
        mid_energy = 0.0
        side_energy = 0.0
        append_mid = mid.append
        append_side = side.append

        # 分析 pass：逐样本两次乘加，同时填充中/侧缓冲，不建其他中间数组
        for x, y in zip(left, right):
            m = (x + y) * 0.5
            s = (x - y) * 0.5
            append_mid(m)
            append_side(s)
            mid_energy += m * m
            side_energy += s * s

        # NaN 会令累加结果变为 NaN，inf 会令其变为 inf：非有限样本一律拒绝
        if not math.isfinite(mid_energy) or not math.isfinite(side_energy):
            # 复位到干净状态，拒绝本次输入
            self._mid_buf = []
            self._side_buf = []
            self._mid_energy = 0.0
            self._side_energy = 0.0
            self._applied_width = 0.0
            self._max_width = math.inf
            self._clamped = False
            self._correlation = 1.0
            raise ValueError("输入样本必须为有限数（不能为 NaN 或 inf）")

        e_m = mid_energy
        e_s = side_energy

        # 由相关度约束解出允许的最大宽度
        if e_s <= 0.0:
            # 无侧向能量：任意宽度相关度恒为 1，无需钳制
            max_width = math.inf
        elif e_m <= 0.0:
            # 纯反向信号：只能收窄到 0
            max_width = 0.0
        else:
            # min_corr 在 (0,1] 且两个能量均为正时，比值恒非负
            max_width = math.sqrt(self._k * (e_m / e_s))

        requested = self._width
        if requested > max_width:
            # 极小的相对内缩量，抵消浮点误差，确保钳制后 rho >= min_corr
            effective = max_width * (1.0 - 1e-12) if math.isfinite(max_width) else max_width
            clamped = True
        else:
            effective = requested
            clamped = False

        # 重建 pass：从中/侧缓冲直接生成输出
        out_left = []
        out_right = []
        append_l = out_left.append
        append_r = out_right.append
        w = effective
        for m, s in zip(mid, side):
            append_l(m + w * s)
            append_r(m - w * s)

        # 输出实际宽度下的相关度
        if e_m <= 0.0 and e_s <= 0.0:
            correlation = 1.0  # 总能量为 0（静音）：约定完全相关
        elif e_m + w * w * e_s <= 0.0:
            correlation = -1.0  # 纯反向且实际宽度为 0：完全反相
        else:
            we = w * w * e_s
            correlation = (e_m - we) / (e_m + we)

        # 提交状态
        self._mid_buf = mid
        self._side_buf = side
        self._mid_energy = e_m
        self._side_energy = e_s
        self._max_width = max_width
        self._applied_width = w
        self._clamped = clamped
        self._correlation = correlation

        return out_left, out_right

    def correlation(self):
        """返回最近一次处理后、实际输出宽度下的左右声道相关度。"""
        return self._correlation

    def clamp_width(self):
        """返回当前（最近一次处理的信号所）允许的最大宽度。"""
        return self._max_width

    def clamped(self):
        """如实返回请求宽度是否因相关度约束被钳制。"""
        return self._clamped
