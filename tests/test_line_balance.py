import unittest
from line_balance import Station, analyze, parse_csv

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

if __name__ == "__main__":
    unittest.main()
