# spectilt

## 题面（可直接粘贴）

按频段给增益改音色，零增益时必须严格直通。构造参数 bands 为正整数，tilt 为有限数，否则抛 ValueError。gain_of(band) 返回该段增益；apply(mag) 返回加权结果；flat() 返回是否直通；energy_ratio() 返回能量比。边界：bands 为 0、band 越界、mag 长度不符、tilt 为 NaN，都要给出确定行为；全部抛 ValueError。硬性能：五十万次 apply（bands=64）总耗时不超过 250 毫秒；朴素做法构造幂表，必然超时。结构性要求：必须维护「每段预计算增益」数组，apply 只做一次乘法赋值。 工作目录为仓库内的 spectilt/。 验收：cd spectilt && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd spectilt && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：音视频处理
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
