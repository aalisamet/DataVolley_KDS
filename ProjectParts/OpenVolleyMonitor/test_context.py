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

    def test_attack_share(self):
        from context_stats import workload
        rows = pilot()
        w = workload(rows[:66], 'HOME', '02')
        self.assertEqual(w['current']['rallies'], [58, 61, 63, 65, 66])
        for key, expected in [('current', 5/7), ('previous', 1/5), ('history', 9/34)]:
            self.assertEqual(w[key]['rate'], expected)
        self.assertEqual(round(w['previous']['changePoints'], 2), 51.43)
        self.assertEqual(round(w['history']['changePoints'], 2), 44.96)
        self.assertIsNone(workload(rows[:54], 'HOME', '02')['current']['rate'])
        self.assertIsNone(workload(rows[:55], 'HOME', '02')['previous']['rate'])
        self.assertIsNone(workload([dict(r, touches=[]) for r in rows[:66]], 'HOME', '02')['current']['rate'])

    def test_rotations(self):
        from context_stats import player_rotations
        rows = pilot()[56:66]
        p = player_rotations(rows, 'HOME', '02')
        self.assertEqual((p['6']['errors'], p['6']['attempts'], p['6']['efficiency']), (2, 2, -1))
        self.assertEqual(p['6']['firstAfterReception'], 2)
        self.assertEqual(p['1']['other'], 1)
        self.assertEqual(sum(v['attempts'] for v in p.values()), 5)
        self.assertIsNone(p['4']['efficiency'])
        r = dict(rows[-1], setterPositionBefore={})
        self.assertEqual(player_rotations([r], 'HOME', '02')['unknown']['errors'], 1)
        self.assertEqual(player_rotations([r], 'AWAY', '02')['unknown']['errors'], 0)
