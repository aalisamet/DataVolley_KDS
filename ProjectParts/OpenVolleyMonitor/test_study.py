import unittest
from controlled_study import stream, evaluate, summary, MatchAnalyzer


class StudyTests(unittest.TestCase):
    def test_matched_inputs(self):
        for attack in [True,False]:
            a,b=[list(stream(1000,s,attack)) for s in ('control','severe')]
            self.assertEqual(a[:40]+a[80:],b[:40]+b[80:])
            self.assertNotEqual(a,b)
            self.assertEqual(list(stream(1000,'control',attack)),a)

    def test_empty_and_control(self):
        empty=summary([evaluate([],MatchAnalyzer(),False)])
        self.assertIsNone(empty['recall'])
        self.assertEqual(empty['unavailable'],1)
        r=evaluate(stream(1000,'control',False),MatchAnalyzer(),True)
        self.assertEqual((r['tp'],r['fn'],r['opportunities']),(0,0,60))
