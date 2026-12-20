import unittest
from experiment_protocol import DEV_SEEDS, TEST_SEEDS, measure, ratio, percentile


class ProtocolTests(unittest.TestCase):
    def test_boundaries(self):
        self.assertFalse(set(DEV_SEEDS)&set(TEST_SEEDS))
        self.assertIsNone(ratio(0,0))
        self.assertIsNone(percentile([], .9))
        self.assertEqual(measure([],2,5)['unavailable'],1)
        with self.assertRaises(ValueError):
            measure([(3,0,0),(3,0,0)],2,5)

    def test_onsets(self):
        points=[(1,1,1),(2,0,1),(3,0,0),(5,1,1),(6,0,0),(8,1,1),(10,0,0)]
        r=measure(points,2,8)
        self.assertEqual((r['tp'],r['fp'],r['delay'],r['opportunityDelay'],r['recovery']),(1,2,3,2,2))
        self.assertEqual(measure(points,2,3)['fn'],1)
        self.assertEqual(measure(points,2,8,True)['fp'],3)
