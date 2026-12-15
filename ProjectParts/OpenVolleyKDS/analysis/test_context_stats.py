import unittest
from context_stats import coverage, duplicate_keys
from test_detectors import event


class CoverageTests(unittest.TestCase):
    def test_no_false_links(self):
        r = event(1, ['#'])
        setter = dict(team='AWAY', playerId='2', skill='SET', evaluationCode='+')
        r['touches'].insert(0, setter)
        self.assertEqual(coverage([r])['paired'], 0)
        setter['team'] = 'HOME'
        self.assertEqual(coverage([r])['paired'], 1)
        setter['playerId'] = None
        self.assertEqual(coverage([r])['paired'], 0)
        self.assertIsNone(coverage([])['pairRate'])
        self.assertEqual(coverage([dict(r, touches=[setter]), event(2, ['#'])])['paired'], 0)
