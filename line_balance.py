"""工业工程生产线平衡小工具。

输入各工序标准时间（秒），计算节拍、平衡率、平滑指数与瓶颈工序，
并给出改善建议。纯标准库，适合课程作业与现场初步分析。
"""
import unicodedata
from dataclasses import dataclass
from xml.sax.saxutils import escape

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

_BAR = "█"

def _display_width(text):
    """按全角占两列计算显示宽度，用于中文名称对齐。"""
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in text)

def _pad_right(text, width):
    gap = width - _display_width(text)
    return text + " " * gap if gap > 0 else text

def _check_stations(stations):
    if not stations:
        raise ValueError("至少需要一道工序")
    if any(s.time <= 0 for s in stations):
        raise ValueError("工序时间必须为正数")

def ascii_chart(stations, takt=None, width=40):
    """ASCII 横向条形图：每工序一行，█ 长度按时间比例（满格=最大时间）。

    takt 给定时在条形区用 | 覆盖需求节拍所在列，图注说明该列含义；
    瓶颈工序行末尾标「← 瓶颈」，图注说明实际节拍线的位置。
    """
    _check_stations(stations)
    if width < 10:
        width = 10
    cycle = max(s.time for s in stations)
    takt_val = takt if takt and takt > 0 else None
    denom = max(cycle, takt_val) if takt_val is not None else cycle
    name_w = max(_display_width(s.name) for s in stations)
    takt_col = None
    if takt_val is not None:
        takt_col = min(max(int(round(takt_val / denom * width)), 0), width - 1)
    lines = []
    for s in stations:
        filled = min(max(int(round(s.time / denom * width)), 1), width)
        cells = [_BAR] * filled + [" "] * (width - filled)
        if takt_col is not None:
            cells[takt_col] = "|"
        line = f"{_pad_right(s.name, name_w)} {''.join(cells)} {s.time:6.1f}s"
        if s.time == cycle:
            line += " ← 瓶颈"
        lines.append(line)
    end_col = min(max(int(round(cycle / denom * width)), 1), width)
    lines.append(f"{' ' * (name_w + 1)} {'-' * width}")
    where = "最右端" if denom == cycle else f"第 {end_col}/{width} 列"
    lines.append(
        f"实际节拍线 = 瓶颈 {cycle:.1f}s，落在条形区{where}；"
        f"满格条形代表最大时间 {denom:.1f}s。")
    if takt_col is not None:
        note = f"| 为需求节拍 {takt_val:.1f}s 的位置（第 {takt_col + 1}/{width} 列）。"
        if takt_val > cycle:
            note += "需求节拍高于全部工序时间，条形已按需求节拍缩放。"
        lines.append(note)
    return "\n".join(lines)

def svg_chart(stations, takt=None, width=720):
    """返回独立 SVG 字符串（横向条形图）：瓶颈红色、其余蓝色。

    takt 给定时画需求节拍竖虚线并标注秒数，可直接用浏览器打开。
    """
    _check_stations(stations)
    if width < 320:
        width = 320
    cycle = max(s.time for s in stations)
    takt_val = takt if takt and takt > 0 else None
    denom = max(cycle, takt_val) if takt_val is not None else cycle
    left, right, top, row_h, bar_h = 150, 130, 58, 30, 18
    plot_w = width - left - right
    axis_y = top + row_h * len(stations) + 6
    height = axis_y + 30

    def x_of(t):
        return left + t / denom * plot_w

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="Helvetica, Arial, sans-serif" '
        'font-size="13">',
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff"/>',
        f'<text x="{left}" y="24" font-size="15" fill="#222">'
        '生产线平衡：各工序标准时间</text>',
        f'<line x1="{left}" y1="{top - 6}" x2="{left}" y2="{axis_y}" '
        'stroke="#999" stroke-width="1"/>',
    ]
    for i, s in enumerate(stations):
        cy = top + i * row_h + row_h / 2
        bar_w = s.time / denom * plot_w
        is_bottleneck = s.time == cycle
        color = "#d64545" if is_bottleneck else "#3b6fd4"
        parts.append(
            f'<text x="{left - 10}" y="{cy + 4:.1f}" text-anchor="end" fill="#333">'
            f'{escape(s.name)}</text>')
        parts.append(
            f'<rect x="{left}" y="{cy - bar_h / 2:.1f}" width="{bar_w:.1f}" '
            f'height="{bar_h}" rx="2" fill="{color}"/>')
        mark = '<tspan fill="#d64545"> · 瓶颈</tspan>' if is_bottleneck else ""
        parts.append(
            f'<text x="{left + bar_w + 6:.1f}" y="{cy + 4:.1f}" fill="#333">'
            f'{s.time:.1f}s{mark}</text>')
    if takt_val is not None:
        x_takt = x_of(takt_val)
        parts.append(
            f'<line x1="{x_takt:.1f}" y1="{top - 12}" x2="{x_takt:.1f}" y2="{axis_y}" '
            'stroke="#d64545" stroke-width="1.4" stroke-dasharray="6 4"/>')
        if x_takt < width - 150:
            anchor, tx = "start", x_takt + 6
        else:
            anchor, tx = "end", x_takt - 6
        parts.append(
            f'<text x="{tx:.1f}" y="{top - 18}" text-anchor="{anchor}" fill="#d64545" '
            f'font-size="12">需求节拍 {takt_val:.1f}s</text>')
    parts.append(
        f'<line x1="{left}" y1="{axis_y}" x2="{left + plot_w}" y2="{axis_y}" '
        'stroke="#999" stroke-width="1"/>')
    parts.append(
        f'<text x="{left}" y="{axis_y + 16}" fill="#666" font-size="11">0s</text>')
    parts.append(
        f'<text x="{left + plot_w}" y="{axis_y + 16}" text-anchor="end" fill="#666" '
        f'font-size="11">{denom:.1f}s</text>')
    parts.append('</svg>')
    return "\n".join(parts)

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
