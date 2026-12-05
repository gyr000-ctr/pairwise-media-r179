"""单一门限会让信号在门限附近反复开关，必须开/关两个阈值做迟滞。构造参数 open_th 与 close_th 为 (0,1) 内有限数且 open_th 大于 close_th，ratio 不小于 1，否则抛 ValueError。process(block) 返回处理结果；open_gate() 返回是否开门；gain() 返回当前增益；hysteresis() 返回两阈值之差。边界：open_th 不大于 close_th、ratio 小于 1、样本 NaN、空 block，都要给出确定行为；其中前两类抛 ValueError，空 block 返回空列表。硬性能：一百万个样本 process 总耗时不超过 300 毫秒；朴素做法整块求最大再统一缩放，必然超时。结构性要求：必须维护「开关状态 + 当前增益」两状态，每样本常数次比较。领域约束：开状态只有低于 close_th 才关，关状态只有高于 open_th 才开，中间带不得改变状态。"""


class GateHyst:
    """单一门限会让信号在门限附近反复开关，必须开/关两个阈值做迟滞。构造参数 open_th 与 close_th 为 (0,1) 内有限数且 open_th 大于 close_th，ratio 不小于 1，否则抛 ValueError。process(block) 返回处理结果；open_gate() 返回是否开门；gain() 返回当前增益；hysteresis() 返回两阈值之差。边界：open_th 不大于 close_th、ratio 小于 1、样本 NaN、空 block，都要给出确定行为；其中前两类抛 ValueError，空 block 返回空列表。硬性能：一百万个样本 process 总耗时不超过 300 毫秒；朴素做法整块求最大再统一缩放，必然超时。结构性要求：必须维护「开关状态 + 当前增益」两状态，每样本常数次比较。领域约束：开状态只有低于 close_th 才关，关状态只有高于 open_th 才开，中间带不得改变状态。"""

    def process(self, block):
        """处理"""
        raise NotImplementedError

    def open_gate(self):
        """是否开门"""
        raise NotImplementedError

    def gain(self):
        """增益"""
        raise NotImplementedError

    def hysteresis(self):
        """迟滞带宽"""
        raise NotImplementedError

