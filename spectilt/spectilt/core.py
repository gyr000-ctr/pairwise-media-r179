"""按频段给增益改音色，零增益时必须严格直通。构造参数 bands 为正整数，tilt 为有限数，否则抛 ValueError。gain_of(band) 返回该段增益；apply(mag) 返回加权结果；flat() 返回是否直通；energy_ratio() 返回能量比。边界：bands 为 0、band 越界、mag 长度不符、tilt 为 NaN，都要给出确定行为；全部抛 ValueError。硬性能：五十万次 apply"""


class SpecTilt:
    """按频段给增益改音色，零增益时必须严格直通。构造参数 bands 为正整数，tilt 为有限数，否则抛 ValueError。gain_of(band) 返回该段增益；apply(mag) 返回加权结果；flat() 返回是否直通；energy_ratio() 返回能量比。边界：bands 为 0、band 越界、mag 长度不符、tilt 为 NaN，都要给出确定行为；全部抛 ValueError。硬性能：五十万次 apply"""

    def __init__(self, bands, tilt):
        """构造"""
        raise NotImplementedError

    def gain_of(self, band):
        """段增益"""
        raise NotImplementedError

    def apply(self, mag):
        """加权"""
        raise NotImplementedError

    def flat(self):
        """是否直通"""
        raise NotImplementedError

    def energy_ratio(self):
        """能量比"""
        raise NotImplementedError

