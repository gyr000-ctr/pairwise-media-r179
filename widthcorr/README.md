# widthcorr

## 题面（可直接粘贴）

拉宽不是越多越好：相关系数掉到阈值以下就该钳住，否则单声道兼容会崩。构造参数 width 为非负有限数，min_corr 为 (0,1] 内有限数，否则抛 ValueError。process(left, right) 返回 (左, 右)；correlation() 返回相关度；clamp_width() 返回当前允许的最大宽度；clamped() 返回是否被钳制。边界：width 为负、min_corr 越界、长度不等、样本 NaN、空输入，都要给出确定行为；其中前两类抛 ValueError，空输入返回空对。硬性能：一百万个样本 process 总耗时不超过 250 毫秒；朴素做法建中间数组，必然超时。结构性要求：必须维护「中/侧两通道缓冲 + 相关度累加器」两张结构，处理逐样本两次乘加。领域约束：被钳制后 process 的实际宽度必须使相关系数不低于 min_corr，clamped() 必须如实反映。 工作目录为仓库内的 widthcorr/。 验收：cd widthcorr && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd widthcorr && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：音视频处理
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
