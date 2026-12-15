import hashlib
import unittest

from inventory import check_digest, verify_scores


class InventoryTest(unittest.TestCase):
    def test_hash_and_duplicate(self):
        seen = set()
        digest = hashlib.sha256(b'pilot').hexdigest()
        with self.assertRaisesRegex(ValueError, 'mismatch'):
            check_digest(b'changed', digest, seen)
        check_digest(b'pilot', digest, seen)
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            check_digest(b'pilot', digest, seen)

    def test_score_crosscheck(self):
        text = '[3SET]\nTrue;;;;25-20;\n[3TEAMS]\n1;H;1;\n2;A;0;'
        rallies = [dict(setNumber=1, winnerTeam=t) for t in ['HOME']*25 + ['AWAY']*20]
        self.assertEqual(verify_scores(text, rallies), [[25, 20]])
        for bad in ('25-21', '1;H;0;'):
            with self.assertRaisesRegex(ValueError, 'totals'):
                verify_scores(text.replace('25-20' if '-' in bad else '1;H;1;', bad), rallies)
