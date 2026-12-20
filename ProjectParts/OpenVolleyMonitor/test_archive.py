import os
import tempfile
import unittest
from pathlib import Path

from server import DEFAULT_DIR
from archive import ARCHIVE, history, metrics, local_path
from replay import FILES, Replay, verified_file
from pilot_models import engine_for


class ArchiveTests(unittest.TestCase):
    folder = Path(os.environ.get('DVW_DIR', DEFAULT_DIR))

    def test_pinned_scope(self):
        self.assertEqual((len(ARCHIVE),len(FILES)), (189,5))
        self.assertEqual(sum(bool(x['warnings']) for x in ARCHIVE.values()), 7)
        self.assertEqual(sum(x['rallies'] for x in ARCHIVE.values()), 29790)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            key = next(iter(ARCHIVE))
            path = local_path(root,key)
            path.parent.mkdir()
            path.write_bytes(b'changed')
            self.assertFalse(list(history(root)))
            with self.assertRaises(ValueError):
                verified_file(root,key)
            with self.assertRaises(ValueError):
                engine_for(root,key,'learned')

    def test_contact_denominators(self):
        touches = [dict(team='HOME',skill='RECEPTION',evaluationCode=e) for e in ('=',None,'#')]
        touches.append(dict(team='AWAY',skill='RECEPTION',evaluationCode='='))
        stats = metrics([dict(sequence=9,touches=touches)],'HOME')
        self.assertEqual(stats['reception'],[1,2,[9]])
        self.assertEqual(stats['blocked'],[0,0,[]])

    def test_local_nebraska(self):
        if not all(local_path(self.folder,k).is_file() for k in ARCHIVE):
            self.skipTest('Optional archive not installed')
        matches = list(history(self.folder))
        self.assertEqual(len(matches),189)
        from archive import prior_matches
        for d,n in [('2019-12-14',21),('2019-11-02',11),('2019-09-14',3)]:
            self.assertEqual(len(prior_matches(matches,'US-98',d)),n)
        observations = []
        splits = []
        for match in matches:
            for i,t in enumerate(match['teams']):
                if t['code']!='US-98':
                    continue
                a,b,seq = t['stats']['reception']
                c,d,_ = match['teams'][1-i]['stats']['reception']
                p5,t5,_ = t['rotations']['5']
                splits.append((p5,t5,a-p5,b-t5,int(p5*(b-t5)>(a-p5)*t5)))
                observations.append((a,b,c,d,int(a*d>c*b)))
                rows = Replay(self.folder,match['id'],1).rows
                for n in seq:
                    self.assertEqual(rows[n-1]['touches'][0]['evaluationCode'],'#')
                    self.assertNotEqual(rows[n-1]['winnerTeam'],('HOME','AWAY')[i])
        self.assertEqual(list(map(sum,zip(*splits))),[22,234,54,1076,13])
        self.assertEqual(len(observations),22)
        self.assertEqual(list(map(sum,zip(*observations))),[76,1310,69,1638,16])
        for key,meta in ARCHIVE.items():
            if meta['warnings']:
                rows = Replay(self.folder,key,1).rows
                self.assertTrue(all(not r['setterPositionBefore'] and r['rotationExclusion'] for r in rows))

    def test_strict_cutoff(self):
        from archive import prior_matches
        records = [dict(date='2019-09-'+d, id=i, teams=[dict(code='US-98')])
                   for i,d in enumerate(['14','13','14','15'])]
        self.assertEqual(prior_matches(records,'US-98','2019-09-14'),[records[1]])
        self.assertFalse(prior_matches(records,'DE-98','2019-09-14'))
        self.assertFalse(prior_matches(records,'US-98','2019-09-13'))

    def test_region_exclusions(self):
        from archive import service_zones
        serve=dict(team='AWAY',skill='SERVE',evaluationCode='#',endZone=5)
        contact=dict(team='HOME',skill='RECEPTION',evaluationCode='=')
        rows=[dict(sequence=i,touches=ts) for i,ts in enumerate([
            [serve,contact],[serve],[dict(serve,endZone=None)],[dict(serve,evaluationCode='=')],
            [serve,dict(contact,evaluationCode=None)]],1)]
        result=service_zones(rows,'HOME')
        self.assertEqual(result['cells']['5'],dict(serves=[1,2,4,5],receptions=[1],errors=[1]))
        self.assertEqual(sum(result['excluded'].values()),4)
