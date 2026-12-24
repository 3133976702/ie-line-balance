"""工业工程生产线平衡小工具。

输入各工序标准时间（秒），计算节拍、平衡率、平滑指数与瓶颈工序，
并给出改善建议。纯标准库，适合课程作业与现场初步分析。
"""
from dataclasses import dataclass

@dataclass
class Station:
    name: str
    time: float  # 标准时间，秒

def analyze(stations, available_seconds=None, target_output=None):
    """stations: list[Station]；可选给出可用工时与目标产量算需求节拍。"""
    if not stations:
        raise ValueError("至少需要一道工序")
    if any(s.time <= 0 for s in stations):
        raise ValueError("工序时间必须为正数")
    total = sum(s.time for s in stations)
    bottleneck = max(stations, key=lambda s: s.time)
    cycle = bottleneck.time  # 实际节拍由瓶颈决定
    balance_rate = total / (len(stations) * cycle)
    smoothness = sum((cycle - s.time) ** 2 for s in stations) ** 0.5
    result = {
        "stations": len(stations),
        "total_time": round(total, 2),
        "cycle_time": round(cycle, 2),
        "bottleneck": bottleneck.name,
        "balance_rate": round(balance_rate, 4),
        "smoothness_index": round(smoothness, 2),
        "idle_time_per_cycle": round(len(stations) * cycle - total, 2),
        "suggestions": [],
    }
    if available_seconds and target_output:
        takt = available_seconds / target_output
        result["takt_time"] = round(takt, 2)
        result["meets_target"] = cycle <= takt
        result["min_stations"] = -(-total // takt)  # ceil
        if cycle > takt:
            result["suggestions"].append(
                f"瓶颈「{bottleneck.name}」{cycle:.1f}s 超过需求节拍 {takt:.1f}s，"
                "需拆分工序、增加并行工位或改善作业方法。")
    if balance_rate < 0.85:
        result["suggestions"].append(
            f"平衡率 {balance_rate:.1%} 偏低，优先把瓶颈「{bottleneck.name}」的部分作业"
            "转移给空闲时间最多的工序，或合并短工序。")
    else:
        result["suggestions"].append(f"平衡率 {balance_rate:.1%} 良好，可继续用 ECRS 做小幅优化。")
    idle = sorted(stations, key=lambda s: cycle - s.time, reverse=True)
    if idle and cycle - idle[0].time > 0:
        result["suggestions"].append(
            f"空闲最多的是「{idle[0].name}」（每周期空闲 {cycle - idle[0].time:.1f}s），"
            "可承接瓶颈工序的辅助作业。")
    return result

def parse_csv(text):
    """解析 '工序名,时间' 每行一条的文本（可带表头）。"""
    stations = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, _, t = line.rpartition(",")
        try:
            stations.append(Station(name.strip(), float(t)))
        except ValueError:
            continue  # 跳过表头
    return stations
