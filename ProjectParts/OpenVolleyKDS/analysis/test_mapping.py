import tempfile
import unittest
from pathlib import Path

from check_mapping import mapped_points
from dvw_attacks import read_dvw
from rotation_model import sideout


def fixture():
    lines = ['[3TEAMS]', '1;H;3;', '2;A;0;', '[3PLAYERS-H]', '0;1;', '[3PLAYERS-V]', '1;2;',
             '[3SET]', *['True;;;;25-0;']*3, '[3SCOUT]']
    for n in range(1, 4):
        for i in range(1, 26):
            lines.extend(['*01SM+;;;;;;;;;2;4;', 'a02RM-', '*01AH#', f'*p{i:02}:00'])
        lines.append(f'**{n}set')
    return '\n'.join(lines)


class MappingTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'sample.dvw'
        self.path.write_text(fixture())

    def test_ids_contacts_and_score_reset(self):
        rows = list(mapped_points(self.path))
        self.assertEqual(len({r['rallyId'] for r in rows}), 75)
        self.assertEqual(rows[25]['scoreBefore'], {'HOME': 0, 'AWAY': 0})
        self.assertEqual(rows[25]['rallyNumberInSet'], 1)
        self.assertEqual(rows[24]['scoreAfter']['HOME'], 25)
        self.assertEqual(sideout(rows[0]), ('AWAY', 4, 0))
        self.assertEqual([c['skill'] for c in rows[0]['touches']], ['SERVE', 'RECEPTION', 'ATTACK'])
        self.path.write_text(fixture().replace('a02RM-', 'a02RM+', 1))
        self.assertNotEqual(next(mapped_points(self.path))['matchId'], rows[0]['matchId'])

    def test_unknown_rotation_preserves_point(self):
        self.path.write_text(fixture().replace(';2;4;', ';2;;', 1))
        first = next(mapped_points(self.path))
        self.assertIsNone(sideout(first))
        self.assertEqual(first['rotationExclusion'], 'unknown receiving rotation')
        self.assertEqual(first['scoreAfter']['HOME'], 1)

    def test_invalid_sources(self):
        for original, replacement, reason in [('[3SCOUT]', '', 'SCOUT'), ('AH#', 'AH?', 'evaluation'),
                                               ('p01:00', 'p02:00', 'score')]:
            self.path.write_text(fixture().replace(original, replacement, 1))
            with self.assertRaisesRegex(ValueError, reason):
                read_dvw(self.path)
