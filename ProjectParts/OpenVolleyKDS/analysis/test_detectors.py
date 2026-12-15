import unittest

from detectors import MatchAnalyzer


def event(sequence, codes=(), *, set_number=1, winner='AWAY'):
    return dict(sequence=sequence, setNumber=set_number, servingTeam='AWAY',
                setterPositionBefore={'HOME': 4, 'AWAY': 4}, winnerTeam=winner,
                touches=[dict(team='HOME', playerId='h2', skill='ATTACK', evaluationCode=code)
                         for code in codes])


class DetectorTests(unittest.TestCase):
    def test_efficiency_alarm_includes_exact_threshold(self):
        analysis = MatchAnalyzer()
        for sequence, code in enumerate('#=//-', 1):
            result = analysis.process(event(sequence, [code]))
            self.assertEqual(len(result['alerts']), int(sequence == 5))
        self.assertEqual(result['alerts'][0]['evidence']['efficiency'], -.4)

    def test_rotation_boundary_duplicate_and_reset(self):
        analysis = MatchAnalyzer()
        for sequence in range(1, 6):
            self.assertEqual(analysis.process(event(sequence))['alerts'], [])
        first = analysis.process(event(6))
        self.assertEqual(first['alerts'][0]['evidence']['cusum'], 3)
        self.assertIsNone(analysis.process(event(6)))
        self.assertEqual(analysis.process(event(7))['alerts'], [])
        new_set = analysis.process(event(8, set_number=2))
        self.assertEqual(new_set['assessments'][0]['evidence']['cusum'], .5)
        self.assertEqual(new_set['alerts'], [])

    def test_learned_baseline_excludes_current_window(self):
        model = dict(prior={'#': .5, '=': .1, '/': .1, 'in_play': .3},
                     residual_threshold=-.6, window_rallies=5)
        analysis = MatchAnalyzer(model)
        for sequence in range(1, 6):
            row = analysis.process(event(sequence, ['/']))
        evidence = row['alerts'][0]['evidence']
        self.assertEqual(evidence['referenceAttacks'], 0)
        self.assertAlmostEqual(evidence['expectedEfficiency'], .3)
        self.assertAlmostEqual(evidence['residual'], -1.3)
        row = analysis.process(event(6, ['/']))
        evidence = row['assessments'][1]['evidence']
        self.assertEqual(evidence['referenceAttacks'], 1)
        self.assertAlmostEqual(evidence['expectedEfficiency'], 5 / 21)

    def test_learned_rotation_threshold_and_missing_observation(self):
        model = dict(probabilities={'4': .65}, threshold=1.0, tolerance=.15)
        analyzer = MatchAnalyzer(rotation_model=model)
        first = analyzer.process(event(1))
        self.assertAlmostEqual(first['assessments'][0]['evidence']['cusum'], .5)
        missing = event(2)
        missing['setterPositionBefore']['HOME'] = None
        self.assertEqual(analyzer.process(missing)['assessments'], [])
        self.assertEqual(analyzer.process(event(3))['alerts'], [])
        result = analyzer.process(event(4))
        evidence = result['alerts'][0]['evidence']
        self.assertAlmostEqual(evidence['cusum'], 1.5)
        self.assertEqual(evidence['expectedSideoutProbability'], .65)
        self.assertEqual(analyzer.process(event(5, set_number=2))['alerts'], [])

    def test_gap_does_not_advance_cursor(self):
        analysis = MatchAnalyzer()
        with self.assertRaises(ValueError):
            analysis.process(event(2))
        self.assertEqual(analysis.cursor, 0)


if __name__ == '__main__':
    unittest.main()
