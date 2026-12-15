import os
import unittest
from pathlib import Path
from unittest.mock import patch

from server import DEFAULT_DIR
from replay import Replay
from pilot_models import engine_for, pilot_models
from protocol import TEST_DATES


class PilotTests(unittest.TestCase):
    folder = Path(os.environ.get('DVW_DIR', DEFAULT_DIR))

    def test_chronological_alarms(self):
        for date, windows, fixed, learned, diff, llr in [
                (TEST_DATES[0], 64, 4, 5, 7, 5), (TEST_DATES[1], 31, 0, 0, 10, 7)]:
            events = Replay(self.folder, date, 1).rows
            for mode, attacks, rotations in [('fixed', fixed, 0), ('learned', learned, diff),
                                              ('likelihood', learned, llr)]:
                engine = engine_for(self.folder, date, mode)
                results = [engine.process(r) for r in events]
                evaluations = [a['evidence'] for r in results for a in r['assessments']
                               if a['type'] == 'EFFICIENCY_COLLAPSE']
                self.assertEqual(len(evaluations), windows)
                self.assertTrue(all(e['attempts'] >= 5 for e in evaluations))
                alerts = [a['type'] for r in results for a in r['alerts']]
                self.assertEqual(alerts.count('EFFICIENCY_COLLAPSE'), attacks)
                self.assertEqual(alerts.count('ROTATIONAL_BOTTLENECK'), rotations)

    def test_no_future_data(self):
        with self.assertRaises(ValueError):
            pilot_models(self.folder, '2018-04-21')
        from replay import verified_file
        with patch('pilot_models.verified_file', wraps=verified_file) as check:
            pilot_models(self.folder, TEST_DATES[0])
            self.assertEqual([c.args[1] for c in check.call_args_list],
                             ['2012-12-28', '2015-01-25', '2018-04-21'])
