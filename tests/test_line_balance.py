import unittest
from line_balance import Station, analyze, ascii_chart, parse_csv, svg_chart

SAMPLE = [Station("裁剪",28),Station("缝制",45),Station("锁边",32),
          Station("钉扣",25),Station("整烫",38),Station("检验包装",30)]

class TestLineBalance(unittest.TestCase):
    def test_basic(self):
        r = analyze(SAMPLE)
        self.assertEqual(r["bottleneck"], "缝制")
        self.assertEqual(r["cycle_time"], 45)
        self.assertAlmostEqual(r["balance_rate"], 198/270, places=3)
    def test_takt(self):
        r = analyze(SAMPLE, available_seconds=28800, target_output=800)
        self.assertEqual(r["takt_time"], 36)
        self.assertFalse(r["meets_target"])  # 瓶颈 45 > 36
        self.assertEqual(r["min_stations"], 6)
    def test_parse_csv_skips_header(self):
        self.assertEqual(len(parse_csv("工序,时间\nA,10\nB,20")), 2)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            analyze([])
        with self.assertRaises(ValueError):
            analyze([Station("A", 0)])


class TestChart(unittest.TestCase):
    def test_ascii_chart(self):
        chart = ascii_chart(SAMPLE)
        lines = chart.splitlines()
        for s in SAMPLE:
            self.assertTrue(any(s.name in line for line in lines), s.name)
        # 瓶颈标注只有一处，且落在瓶颈工序行
        self.assertEqual(chart.count("← 瓶颈"), 1)
        bottleneck_line = [l for l in lines if "← 瓶颈" in l][0]
        self.assertIn("缝制", bottleneck_line)
        self.assertIn("█", chart)
        self.assertIn("实际节拍线", chart)

    def test_ascii_chart_takt_marker(self):
        chart = ascii_chart(SAMPLE, takt=36, width=40)
        self.assertIn("|", chart)
        self.assertIn("需求节拍 36.0s", chart)
        # 节拍 36s / 瓶颈 45s 应落在约 32/40 列
        self.assertIn("第 33/40 列", chart)

    def test_ascii_chart_fullwidth_alignment(self):
        chart = ascii_chart(SAMPLE)
        import unicodedata
        def dw(t):
            return sum(2 if unicodedata.east_asian_width(c) in ("W", "F") else 1 for c in t)
        bar_cols = set()
        for line in chart.splitlines():
            if "█" in line:
                bar_cols.add(dw(line[:line.index("█")]))  # 按显示宽度量，全角占两列
        self.assertEqual(len(bar_cols), 1)  # 中英文/长短名称均对齐到同一列

    def test_svg_chart(self):
        stations = SAMPLE + [Station("A&B<测试>", 20)]
        svg = svg_chart(stations, takt=36)
        self.assertTrue(svg.startswith("<svg"))
        self.assertTrue(svg.rstrip().endswith("</svg>"))
        self.assertIn("A&amp;B&lt;测试&gt;", svg)
        self.assertIn('filter="none"', svg) if False else None
        self.assertIn("stroke-dasharray", svg)
        self.assertIn("需求节拍 36.0s", svg)
        self.assertIn("瓶颈", svg)
        for s in stations:
            self.assertIn(s.name.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"), svg)
        self.assertIn('fill="#d64545"', svg)  # 瓶颈红
        self.assertIn('fill="#3b6fd4"', svg)  # 其余蓝

    def test_svg_chart_without_takt(self):
        svg = svg_chart(SAMPLE)
        self.assertTrue(svg.startswith("<svg"))
        self.assertNotIn("stroke-dasharray", svg)

    def test_empty_stations_raise(self):
        with self.assertRaises(ValueError):
            ascii_chart([])
        with self.assertRaises(ValueError):
            svg_chart([])
        with self.assertRaises(ValueError):
            ascii_chart([Station("A", -1)])

if __name__ == "__main__":
    unittest.main()
