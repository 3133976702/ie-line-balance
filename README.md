# ie-line-balance

工业工程生产线平衡小工具：输入各工序标准时间，算节拍、平衡率、平滑指数和瓶颈，并给出改善建议。纯 Python 标准库，零依赖。

## 功能

- 实际节拍（由瓶颈工序决定）、生产线平衡率、平滑指数、每周期总空闲时间
- 给定可用工时与目标产量时，算需求节拍（Takt Time）、是否达标、理论最少工位数
- 改善建议：瓶颈拆分/并行、作业转移、ECRS 优化方向

公式：平衡率 = 各工序时间总和 ÷（工位数 × 节拍）；需求节拍 = 可用工时 ÷ 目标产量。

## 安装

```bash
git clone <仓库地址>
cd ie-line-balance
```

Python 3.8+，无需第三方包。

## 用法

准备 CSV（每行 `工序名,标准时间秒`，可带表头），见 `examples/sample.csv`：

```bash
python3 cli.py examples/sample.csv --available 28800 --target 800
```

代码调用：

```python
from line_balance import Station, analyze
result = analyze([Station("裁剪", 28), Station("缝制", 45)],
                 available_seconds=28800, target_output=800)
print(result["balance_rate"], result["bottleneck"], result["suggestions"])
```

## 示例

示例数据 6 道工序（裁剪 28s、缝制 45s、锁边 32s、钉扣 25s、整烫 38s、检验包装 30s），
8 小时目标 800 件：需求节拍 36s，瓶颈缝制 45s 超标，平衡率约 73.3%，
建议拆分缝制或增加并行工位。

## 测试

```bash
python3 -m unittest discover -s tests -v
```

## 许可

MIT

## 图表输出

```bash
python3 cli.py examples/sample.csv --available 28800 --target 800 --chart ascii
python3 cli.py examples/sample.csv --available 28800 --target 800 --chart svg --svg-out chart.svg
```

ASCII 图在终端直接看各工序条形、瓶颈标注和需求节拍位置；SVG 是独立文件，浏览器打开即可放进报告。代码里可用 `ascii_chart(stations, takt=36)` / `svg_chart(stations, takt=36)`。
