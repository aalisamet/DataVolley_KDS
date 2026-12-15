import math
import unittest

from detectors import MatchAnalyzer, likelihood_step
from test_detectors import event
from train_rotation import calibrate


class LikelihoodTest(unittest.TestCase):
    model = dict(probabilities={'4': .5, '2': .5}, tolerance=.15, threshold=.4)

    def test_binary_likelihood(self):
        self.assertAlmostEqual(likelihood_step(.5, 0), math.log(.625/.5))
        self.assertAlmostEqual(likelihood_step(.5, 1), math.log(.375/.5))
        for p in [0, 1, -1, float('nan'), float('inf')]:
            with self.assertRaises(ValueError):
                likelihood_step(p, 1)
        with self.assertRaises(ValueError):
            likelihood_step(.5, None)
        with self.assertRaises(ValueError):
            MatchAnalyzer(likelihood=True)

    def test_loss_recovery_separation_reset(self):
        engine = MatchAnalyzer(rotation_model=self.model, likelihood=True)
        def apply(i, rotation=4, serving='AWAY', winner='AWAY', group=1):
            row = event(i, winner=winner, set_number=group)
            row.update(servingTeam=serving, setterPositionBefore=dict(HOME=rotation, AWAY=rotation))
            return engine.process(row)
        self.assertFalse(apply(1)['alerts'])
        self.assertFalse(apply(2, 2)['alerts'])
        self.assertFalse(apply(3, serving='HOME', winner='HOME')['alerts'])
        self.assertFalse(apply(4, None)['assessments'])
        hit, = apply(5)['alerts']
        self.assertEqual(hit['evidence']['alternativeProbability'], .375)
        self.assertFalse(apply(6, winner='HOME')['anomalous'])
        self.assertFalse(apply(7, winner='HOME')['anomalous'])
        self.assertFalse(apply(8)['alerts'])
        self.assertFalse(apply(9, group=2)['alerts'])

    def test_equal_budget(self):
        rows = [event(i) for i in range(1, 21)]
        diff, llr = [calibrate(self.model, rows, likelihood=mode) for mode in (False, True)]
        self.assertEqual(diff[1:], (20, 2))
        self.assertEqual(llr[1:], diff[1:])
        self.assertNotEqual(diff[0], llr[0])
