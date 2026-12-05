"""削波把峰顶拍平，峰高只能靠两侧斜率外推，平台外的样本不得改动。构造参数 plateau 为不小于 2 的整数，ceiling 为 (0,1] 内有限数，否则抛 ValueError。repair(block) 返回重建结果；peaks() 返回峰顶估计；residual() 返回平台外插值偏差；count() 返回修复平台数。边界：plateau 为 1、ceiling 为 0、平台贴边无法外推、样本 NaN，都要给出确定行为；全部抛 ValueError。硬性能：一百万个样本 repair 一次总耗时不超过 300 毫秒；朴素做法全局拟合，必然超时。结构性要求：必须维护「平台起止游标」，单趟扫描，每个平台只做两次小插值。"""


class ClipRepair:
    """削波把峰顶拍平，峰高只能靠两侧斜率外推，平台外的样本不得改动。构造参数 plateau 为不小于 2 的整数，ceiling 为 (0,1] 内有限数，否则抛 ValueError。repair(block) 返回重建结果；peaks() 返回峰顶估计；residual() 返回平台外插值偏差；count() 返回修复平台数。边界：plateau 为 1、ceiling 为 0、平台贴边无法外推、样本 NaN，都要给出确定行为；全部抛 ValueError。硬性能：一百万个样本 repair 一次总耗时不超过 300 毫秒；朴素做法全局拟合，必然超时。结构性要求：必须维护「平台起止游标」，单趟扫描，每个平台只做两次小插值。"""

    def __init__(self, plateau, ceiling):
        """构造"""
        raise NotImplementedError

    def repair(self, block):
        """重建"""
        raise NotImplementedError

    def peaks(self):
        """峰顶"""
        raise NotImplementedError

    def residual(self):
        """偏差"""
        raise NotImplementedError

    def count(self):
        """平台数"""
        raise NotImplementedError

