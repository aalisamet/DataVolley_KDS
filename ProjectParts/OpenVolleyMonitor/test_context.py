import os
import unittest
from pathlib import Path

from server import DEFAULT_DIR
from replay import FILES, Replay, verified_file
from context_stats import coverage, duplicate_keys
from inventory import section


def pilot(date='2019-03-01'):
    return Replay(Path(os.environ.get('DVW_DIR', DEFAULT_DIR)), date, 1).rows


class QualityTests(unittest.TestCase):
    def test_pilot(self):
        seen = [set(), set(), set()]
        counts = []
        for key in FILES:
            rows = pilot(key)
            path = verified_file(Path(os.environ.get('DVW_DIR', DEFAULT_DIR)), key)
            teams = [line[1] for line in section(path.read_text('latin1'), 'TEAMS')]
            for group, value in zip(seen, duplicate_keys(rows, key, teams)):
                self.assertNotIn(value, group)
                group.add(value)
            counts.append(coverage(rows))
        self.assertEqual(sum(c['rallies'] for c in counts), 828)
        self.assertEqual(sum(c['rotations'] for c in counts), 826)
        self.assertEqual(sum(c['skills']['ATTACK'] for c in counts), 1141)
        self.assertEqual([c['paired'] for c in counts], [27, 79, 110, 246, 2])
