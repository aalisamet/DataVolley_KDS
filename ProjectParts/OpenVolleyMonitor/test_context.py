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


def through(limit=66, date='2019-03-01', mode='learned'):
    from coaching import describe
    from pilot_models import engine_for
    engine = engine_for(Path(os.environ.get('DVW_DIR', DEFAULT_DIR)), date, mode)
    history = []
    for row in pilot(date)[:limit]:
        result = engine.process(row)
        history.append(dict(rally=row, analysis=result, context=describe(history, row, result)))
    return history


class LinkTests(unittest.TestCase):
    def test_prefix_and_uniqueness(self):
        from coaching import describe
        past = through()
        full = through(193)
        self.assertEqual(past, full[:66])
        ids = [s['alarmId'] for item in full for s in item['context']['subjects'] if 'alarmId' in s]
        self.assertEqual(len(set(ids)), 12)
        self.assertEqual(len(ids), 12)
        item = past[-1]
        with self.assertRaises(ValueError):
            describe(past, item['rally'], item['analysis'])
        with self.assertRaises(ValueError):
            describe(past[:-2], item['rally'], item['analysis'])
        with self.assertRaises(ValueError):
            describe(past[:-1], dict(item['rally'], matchId='other'), item['analysis'])
        for x in full:
            for s in x['context']['subjects']:
                self.assertTrue(all(full[n-1]['rally']['setNumber'] == x['rally']['setNumber']
                                    for n in s['rallies']))

    def test_guidance(self):
        player = next(s for s in through()[-1]['context']['subjects'] if s['playerId'] == '02')
        advice = player['guidance']
        self.assertIn('51,43', advice['findings'][0])
        self.assertIn('P6', advice['review'][-1])
        self.assertTrue(any('blokla' in x for x in advice['findings']))
        self.assertTrue(advice['limits'])
        fixed = through(mode='fixed')[-1]['context']['subjects']
        self.assertFalse(next(s for s in fixed if s['playerId']=='02')['guidance']['review'])

    def test_set_distribution(self):
        from context_stats import distribution
        d = distribution(pilot()[:66], 'HOME', '02')
        s = next(a for a in d['setters'] if a['setter']=='04')
        self.assertEqual(s['current'], dict(n=4, d=6, rallies=[58, 63, 65, 66]))
        self.assertEqual((s['previous']['n'], s['previous']['d']), (1, 3))
        self.assertTrue(all(d['sensitivity'].values()))
        low = distribution(pilot('2020-08-11'), 'HOME', '02')
        self.assertFalse(low['setters'])
        self.assertIn('80', low['reason'])

    def test_first_attack_chain(self):
        from context_stats import reception_chains
        rows = pilot()[56:66]
        c = reception_chains(rows, 'HOME', '02')
        self.assertEqual([x['sequence'] for x in c['chains']], [58, 63, 65, 66])
        self.assertEqual(c['excluded']['serveError'], 1)
        ts = rows[-1]['touches']
        altered = [dict(rows[-1], touches=touches) for touches in
                   ([dict(ts[0], evaluationCode='#'), *ts[1:]], ts[:2]+ts[3:],
                    ts[:2]+[ts[0]]+ts[2:], ts[:2]+[dict(ts[2], skill='FREEBALL')]+ts[3:])]
        c = reception_chains(altered, 'HOME')
        self.assertEqual(c['excluded'], {'ace':1, 'interrupted':1, 'freeball':1})
        self.assertEqual(c['missingSet'], 1)

    def test_serve_distributions(self):
        from context_stats import serve_distribution
        rows = pilot()
        service = serve_distribution(rows[64:66], 'HOME')['servers']['05']
        self.assertEqual(service['rallies'], [65, 66])
        self.assertEqual(service['receivers'], {'07':1, '14':1})
        self.assertEqual(service['zones'], {'9':1, '6':1})
        self.assertEqual(sum(sum(s['zones'].values()) for team in ['HOME','AWAY']
                             for s in serve_distribution(rows, team)['servers'].values()), 193)
        ace = dict(rows[65], touches=[dict(rows[65]['touches'][0], evaluationCode='#', endZone=None)])
        item = serve_distribution([ace], 'HOME')['servers']['05']
        self.assertEqual((item['unknown'],item['noZone'],item['aces']), (1,1,1))

    def test_block_contact(self):
        from context_stats import block_evidence
        rows = pilot()[56:66]
        b = block_evidence(rows, 'HOME', '02')
        self.assertEqual((b['attempts'], b['confirmed'], b['continued']), (5, [], [61]))
        attack = dict(rows[-1]['touches'][-1], evaluationCode='/')
        block = dict(skill='BLOCK', team='AWAY', evaluationCode='#')
        for case, touches in [('unpaired', [attack]), ('confirmed', [attack, block]),
                              ('conflicting', [attack, dict(block, evaluationCode='+')])]:
            b = block_evidence([dict(rows[-1], touches=touches)], 'HOME')
            self.assertEqual(b[case], [66])
