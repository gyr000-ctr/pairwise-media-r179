"""两条录音节拍对不齐，要带位移限制做动态规划求最小累计偏移。构造参数 max_shift 为非负整数，否则抛 ValueError。align(a, b) 返回路径；cost() 返回累计代价；shift_at(i) 返回第 i 点位移；path_len() 返回路径长度。边界：序列为空、时刻非递增、max_shift 为负、时刻 NaN，都要给出确定行为；全部抛 ValueError。硬性能：两千乘两千网格对齐一次总耗时不超过 300 毫秒；朴素做法全网格搜索，必然超时。结构性要求：必须维护「按位移分带的前一行最小值」，只在带内推进。"""


class BeatAlign:
    """两条录音节拍对不齐，要带位移限制做动态规划求最小累计偏移。构造参数 max_shift 为非负整数，否则抛 ValueError。align(a, b) 返回路径；cost() 返回累计代价；shift_at(i) 返回第 i 点位移；path_len() 返回路径长度。边界：序列为空、时刻非递增、max_shift 为负、时刻 NaN，都要给出确定行为；全部抛 ValueError。硬性能：两千乘两千网格对齐一次总耗时不超过 300 毫秒；朴素做法全网格搜索，必然超时。结构性要求：必须维护「按位移分带的前一行最小值」，只在带内推进。"""

    def __init__(self, max_shift):
        """构造"""
        raise NotImplementedError

    def align(self, a, b):
        """对齐"""
        raise NotImplementedError

    def cost(self):
        """累计代价"""
        raise NotImplementedError

    def shift_at(self, i):
        """位移"""
        raise NotImplementedError

    def path_len(self):
        """路径长度"""
        raise NotImplementedError

