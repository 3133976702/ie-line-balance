#!/usr/bin/env python3
"""用法：python3 cli.py examples/sample.csv --available 28800 --target 800"""
import argparse, json
from line_balance import analyze, parse_csv

def main():
    p = argparse.ArgumentParser(description="生产线平衡分析")
    p.add_argument("csv", help="工序 CSV 文件：每行 工序名,标准时间(秒)")
    p.add_argument("--available", type=float, help="可用工时（秒），如 8 小时=28800")
    p.add_argument("--target", type=float, help="目标产量（件）")
    a = p.parse_args()
    with open(a.csv, encoding="utf-8") as f:
        stations = parse_csv(f.read())
    print(json.dumps(analyze(stations, a.available, a.target), ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
