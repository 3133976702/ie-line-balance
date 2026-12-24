#!/usr/bin/env python3
"""用法：python3 cli.py examples/sample.csv --available 28800 --target 800 --chart ascii"""
import argparse, json
from line_balance import analyze, ascii_chart, parse_csv, svg_chart

def main():
    p = argparse.ArgumentParser(description="生产线平衡分析")
    p.add_argument("csv", help="工序 CSV 文件：每行 工序名,标准时间(秒)")
    p.add_argument("--available", type=float, help="可用工时（秒），如 8 小时=28800")
    p.add_argument("--target", type=float, help="目标产量（件）")
    p.add_argument("--chart", choices=("none", "ascii", "svg"), default="none",
                   help="图表输出：none 只输出 JSON；ascii 在 JSON 后打印 ASCII 条形图；"
                        "svg 把 SVG 写入 --svg-out 文件")
    p.add_argument("--svg-out", default="chart.svg",
                   help="--chart svg 的输出文件路径，默认 chart.svg")
    a = p.parse_args()
    with open(a.csv, encoding="utf-8") as f:
        stations = parse_csv(f.read())
    result = analyze(stations, a.available, a.target)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if a.chart == "none":
        return
    takt = result.get("takt_time")
    if a.chart == "ascii":
        print()
        print(ascii_chart(stations, takt))
    else:
        path = a.svg_out or "chart.svg"
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg_chart(stations, takt))
        print(f"SVG 图表已写入：{path}")

if __name__ == "__main__":
    main()
