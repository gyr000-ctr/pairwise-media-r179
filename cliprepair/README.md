# cliprepair

## 题面（可直接粘贴）

削波把峰顶拍平，峰高只能靠两侧斜率外推，平台外的样本不得改动。构造参数 plateau 为不小于 2 的整数，ceiling 为 (0,1] 内有限数，否则抛 ValueError。repair(block) 返回重建结果；peaks() 返回峰顶估计；residual() 返回平台外插值偏差；count() 返回修复平台数。边界：plateau 为 1、ceiling 为 0、平台贴边无法外推、样本 NaN，都要给出确定行为；全部抛 ValueError。硬性能：一百万个样本 repair 一次总耗时不超过 300 毫秒；朴素做法全局拟合，必然超时。结构性要求：必须维护「平台起止游标」，单趟扫描，每个平台只做两次小插值。 工作目录为仓库内的 cliprepair/。 验收：cd cliprepair && python -m pytest tests -q。 实现只允许使用 Python 标准库。

## 运行方式

```bash
cd cliprepair && python -m pytest tests -q
```

初始 15 failed（实现前）。仅使用 Python 标准库。

## 字段

- 所属领域：游戏、图形与多媒体
- 子方向：音视频处理
- 任务类型：Bugfix
- 语言/框架：Python 3, pytest
- 环境可复现等级：无外部依赖
