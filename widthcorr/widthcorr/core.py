"""拉宽不是越多越好：相关系数掉到阈值以下就该钳住，否则单声道兼容会崩。构造参数 width 为非负有限数，min_corr 为 (0,1] 内有限数，否则抛 ValueError。process(left, right) 返回 (左, 右)；correlation() 返回相关度；clamp_width() 返回当前允许的最大宽度；clamped() 返回是否被钳制。边界：width 为负、min_corr 越界、长度不等、样本 NaN、空输入，都要给出确定行为；其中前两类抛 ValueError，空输入返回空对。硬性能：一百万个样本 process 总耗时不超过 250 毫秒；朴素做法建中间数组，必然超时。结构性要求：必须维护「中/侧两通道缓冲 + 相关度累加器」两张结构，处理逐样本两次乘加。领域约束：被钳制后 process 的实际宽度必须使相关系数不低于 min_corr，clamped() 必须如实反映。"""


class WidthCorr:
    """拉宽不是越多越好：相关系数掉到阈值以下就该钳住，否则单声道兼容会崩。构造参数 width 为非负有限数，min_corr 为 (0,1] 内有限数，否则抛 ValueError。process(left, right) 返回 (左, 右)；correlation() 返回相关度；clamp_width() 返回当前允许的最大宽度；clamped() 返回是否被钳制。边界：width 为负、min_corr 越界、长度不等、样本 NaN、空输入，都要给出确定行为；其中前两类抛 ValueError，空输入返回空对。硬性能：一百万个样本 process 总耗时不超过 250 毫秒；朴素做法建中间数组，必然超时。结构性要求：必须维护「中/侧两通道缓冲 + 相关度累加器」两张结构，处理逐样本两次乘加。领域约束：被钳制后 process 的实际宽度必须使相关系数不低于 min_corr，clamped() 必须如实反映。"""

    def process(self, left, right):
        """处理"""
        raise NotImplementedError

    def correlation(self):
        """相关度"""
        raise NotImplementedError

    def clamp_width(self):
        """允许宽度"""
        raise NotImplementedError

    def clamped(self):
        """是否钳制"""
        raise NotImplementedError

