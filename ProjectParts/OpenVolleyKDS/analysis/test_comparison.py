import unittest

from compare_rotation import compare
from test_detectors import event


class ComparisonTest(unittest.TestCase):
    def test_paired_no_test_leakage(self):
        train = [[event(i, winner='HOME' if i % 2 else 'AWAY') for i in range(1, 21)]]
        calibration = [event(i) for i in range(1, 21)]
        loss = compare(train, calibration, [event(i) for i in range(1, 31)])
        win = compare(train, calibration, [event(i, winner='HOME') for i in range(1, 31)])
        self.assertEqual(len(loss), 5)
        for name, row in loss.items():
            self.assertEqual(row['threshold'], win[name]['threshold'])
            self.assertEqual(row['eligible'], 30)
            self.assertGreater(row['flagged_rallies'], row['alarms'])
            self.assertEqual(win[name]['alarms'], 0)
            if name != 'demo':
                self.assertLessEqual(row['calibration_flags'], 2)
        self.assertEqual(loss['rotation']['brier'], loss['likelihood']['brier'])
        self.assertEqual(loss['demo']['brier'], loss['fixed']['brier'])
