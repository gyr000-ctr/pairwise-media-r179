# gatehyst

## 题面（可直接粘贴）

单一门限会让信号在门限附近反复开关，必须开/关两个阈值做迟滞。构造参数 open_th 与 close_th 为 (0,1) 内有限数且 open_th 大于 close_th，ratio 不小于 1，否则抛 ValueError。process(block) 返回处理结果；open_gate() 返回是否开门；gain() 返回当前增益；hysteresis() 返回两阈值之差。边界：open_th 不大于 close_th、ratio 小于 1、样本 NaN、空 block，都要给出确定行为；其中前两类抛 ValueError，空 block 返回空列表。硬性能：一百万个样本 process 总耗时不超过 300 毫秒；朴素做法整块求最大再统一缩放，必然超时。结构性要求：必须维护「开关状态 + 当前增益」两状态，每样本常数次比较。领域约束：开状态只有低于 close_th 才关，关状态只有高于 open_th 才开，中间带不得改变状态。 工作目录为仓库内的 gatehyst/。 验收：cd gatehyst && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd gatehyst && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：音视频处理
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
