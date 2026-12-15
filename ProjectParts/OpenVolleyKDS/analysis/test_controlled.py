"""Controlled detector timing with the frozen final pilot, never used to fit it."""
import json
import unittest
from pathlib import Path

from attack_model import load_model
from detectors import MatchAnalyzer
from rotation_model import load_rotation_model
from test_detectors import event

HERE = Path(__file__).resolve().parent


def engine(llr=False):
    attack = load_model(HERE / 'attack_model_v1.json')
    rotation = load_rotation_model(HERE / 'rotation_model_v1.json')
    if llr:
        results = json.loads((HERE.parent / 'reports/rotation_comparison.json').read_text())
        rotation['threshold'] = results['2020-08-11']['likelihood']['threshold']
    return MatchAnalyzer(attack, rotation_model=rotation, likelihood=llr)


def run_losses(rotation, llr):
    detector = engine(llr)
    starts = []
    for i in range(1, 19):
        row = event(i, winner='AWAY' if i <= 6 else 'HOME')
        row['setterPositionBefore']['HOME'] = rotation
        result = detector.process(row)
        if result['alerts']:
            starts.append(i)
        if detector.process(row) is not None:
            raise AssertionError('Duplicate accepted')
    return starts, result['assessments'][0]['evidence']['cusum']


class ControlledTest(unittest.TestCase):
    def test_detection_and_recovery(self):
        for rot, llr, expected in [(2, False, 3), (4, False, 2), (2, True, 4), (4, True, 2)]:
            with self.subTest(rotation=rot, likelihood=llr):
                self.assertEqual(run_losses(rot, llr), ([expected], 0))

    def test_early_recovery(self):
        for llr in (False, True):
            detector = engine(llr)
            detector.process(event(1))
            recovered = detector.process(event(2, winner='HOME'))
            self.assertFalse(recovered['anomalous'])

    def test_attack_window_and_set_reset(self):
        detector = engine()
        for i in range(1, 11):
            row = event(i, ['/'] if i <= 5 else [], winner='HOME')
            result = detector.process(row)
            self.assertEqual(bool(result['alerts']), i == 10)
        hit, = result['alerts']
        self.assertEqual(hit['evidence']['referenceAttacks'], 0)
        self.assertEqual(hit['evidence']['attempts'], 5)
        self.assertEqual(hit['evidence']['efficiency'], -1)
        after = detector.process(event(11, ['/'], set_number=2))
        self.assertEqual(len(after['assessments']), 1)
        self.assertEqual(after['assessments'][0]['evidence']['previousCusum'], 0)

    def test_insufficient_attempts(self):
        detector = engine()
        for i in range(1, 11):
            result = detector.process(event(i, ['/'] if i <= 4 else [], winner='HOME'))
        self.assertEqual([a['type'] for a in result['assessments']], ['ROTATIONAL_BOTTLENECK'])
