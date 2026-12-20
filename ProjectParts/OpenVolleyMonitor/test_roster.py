import os
import unittest
from pathlib import Path
from server import DEFAULT_DIR
from archive import history
from roster import profiles


def player(shirt, code='id', name='Demo'):
    return ['0',shirt]+['']*6+[code,name,'A']


class RosterTest(unittest.TestCase):
    def test_identity(self):
        def key(row, club='a', game='1'):
            return profiles([row],[],'HOME',club,game)['players'][0]['key']
        self.assertEqual(key(player('1')),key(player('3'),game='2'))
        self.assertNotEqual(key(player('1')),key(player('1'),club='b'))
        self.assertNotEqual(key(player('1')),key(player('1',name='Other')))
        self.assertNotEqual(key(player('1','')),key(player('1',''),game='2'))
        self.assertFalse(profiles([player('1'),player('1')],[],'HOME','a','1')['players'])

    def test_denominators(self):
        touches=[dict(skill='ATTACK',playerId=n,evaluationCode=c,team='HOME')
                 for n,c in [('02','#'),('02','='),('02','/'),('02','?'),(None,'+')]]
        group=profiles([player('2')],[dict(touches=touches,sequence=4)],'HOME','a','1')
        p=group['players'][0]
        self.assertEqual((group['total'],p['attempts'],p['kills'],p['errors'],p['blocks']),(4,3,1,1,1))
        self.assertEqual(p['refs'],[4,4])

    def test_archive_totals(self):
        rows=list(history(Path(os.environ.get('DVW_DIR',DEFAULT_DIR))))
        if len(rows)!=189:
            self.skipTest('Optional archive not installed')
        roster=[]
        for row in rows:
            for t in row['teams']:
                squad=t['squad']
                self.assertEqual(squad['total'],t['stats']['attack'][1])
                if t['code']=='US-98':
                    roster.extend(squad['players'])
        self.assertEqual((len(roster),len({p['key'] for p in roster})),(352,16))
        self.assertEqual(sum(p['attempts'] for p in roster),2598)
        self.assertEqual(sum(p['receptionErrors'] for p in roster),76)
