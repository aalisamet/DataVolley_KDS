import unittest
from reception import context


class ReceptionTest(unittest.TestCase):
    def test_no_terminal_or_future_evidence(self):
        s = dict(skill='SERVE', team='AWAY', evaluationCode='+')
        r = dict(skill='RECEPTION', team='HOME', evaluationCode='-')
        self.assertIsNone(context([s, r], 'HOME'))
        self.assertIsNone(context([dict(s, evaluationCode='#'), r, {}], 'HOME'))
        self.assertIsNone(context([s, dict(r, evaluationCode='='), {}], 'HOME'))
        self.assertIsNone(context([s, r, {}], 'AWAY'))
        for result in ['#', '=']:
            self.assertEqual(context([s, r, dict(evaluationCode=result)], 'HOME'), '-')
