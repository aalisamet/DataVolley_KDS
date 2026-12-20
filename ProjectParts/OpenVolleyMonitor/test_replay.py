"""Run from OpenVolleyMonitor with the five verified local matches."""
import json
import os
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from server import HTTPServer, Monitor, MatchAnalyzer
from replay import DEFAULT_DIR, FILES, verified_file
from check_mapping import mapped_points


class QuietMonitor(Monitor):
    def log_message(self, *args):
        pass


class ReplayTest(unittest.TestCase):
    def setUp(self):
        self.server = HTTPServer(('127.0.0.1', 0), QuietMonitor)
        self.server.dvw_dir = Path(os.environ.get('DVW_DIR', DEFAULT_DIR))
        self.server.matches = {}
        thread = threading.Thread(target=self.server.serve_forever, args=(.01,), daemon=True)
        thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def request(self, route, body=None):
        url = f'http://127.0.0.1:{self.server.server_port}/' + route
        data = json.dumps(body).encode() if body is not None else None
        with urlopen(Request(url, data=data), timeout=5) as response:
            return json.load(response)

    def start(self, key, **options):
        return self.request('matches', dict(source='DATAVOLLEY', pilotId=key,
                                            intervalMs=60000, **options))['matchId']

    def test_invalid_clubs(self):
        for opponent in ("MAVI", "REAL", None):
            with self.assertRaises(HTTPError) as error:
                self.request("matches", dict(scenario="NORMAL", seed=42, intervalMs=1, homeTeamId="MAVI", awayTeamId=opponent))
            self.assertEqual(error.exception.code,400)

    def test_complete_matches(self):
        catalog = self.request('dvw-matches')['items']
        catalog = [row for row in catalog if row['id'] in FILES]
        self.assertEqual([row['id'] for row in catalog], list(FILES))
        for item in catalog:
            self.assertIsNone(item['error'])
            key = item['id']
            session = self.start(key)
            url = 'matches/' + session
            first = self.request(url)
            self.assertEqual(first['nextAfter'], 1)
            self.assertEqual(self.request(url), first)
            self.assertEqual(self.request(url+'?after=1')['items'], [])
            self.server.matches[session][2].start -= 60000
            rest = self.request(url+'?after=1')
            rows = first['items'] + rest['items']
            self.assertEqual(len(rows), FILES[key]['rallies'])
            self.assertEqual(self.request(url+'?after='+str(len(rows)))['status'], 'FINISHED')
            self.assertEqual(self.request(url)['items'], rows)
            detector = MatchAnalyzer()
            for record, event in zip(rows, mapped_points(verified_file(self.server.dvw_dir, key)), strict=True):
                self.assertEqual(record['rally'], event)
                self.assertEqual(record['analysis'], detector.process(event))

    def test_isolated_sessions(self):
        a, b = [self.start(next(iter(FILES))) for _ in range(2)]
        self.assertNotEqual(a, b)
        self.server.matches[a][2].start -= 60000
        self.assertEqual(self.request('matches/'+a)['nextAfter'], 118)
        self.assertEqual(self.request('matches/'+b)['nextAfter'], 1)

    def test_rejected_input(self):
        key = next(iter(FILES))
        for name, options in [('../file', {}), (key, {'path': '/tmp/other'})]:
            with self.assertRaises(HTTPError) as error:
                self.start(name, **options)
            self.assertEqual(error.exception.code, 400)
        with tempfile.TemporaryDirectory() as folder:
            self.server.dvw_dir = Path(folder)
            path = Path(folder) / FILES[key]['source'].split('/')[-1]
            for data in (None, b'changed'):
                if data:
                    path.write_bytes(data)
                self.assertTrue(self.request('dvw-matches')['items'][0]['error'])
                with self.assertRaises(HTTPError) as error:
                    self.start(key)
                self.assertEqual(error.exception.code, 400)

    def test_model_selection(self):
        date = '2019-03-01'
        for mode, expected in [('fixed', 4), ('learned', 5), ('likelihood', 5)]:
            session = self.start(date, model=mode)
            self.server.matches[session][2].start -= 60000
            rows = self.request('matches/'+session)['items']
            hits = [a['evidence'] for row in rows for a in row['analysis']['alerts']
                    if a['type'] == 'EFFICIENCY_COLLAPSE']
            self.assertEqual(len(hits), expected)
            if mode != 'fixed':
                for hit in hits:
                    self.assertAlmostEqual(hit['residual'], hit['efficiency'] - hit['expectedEfficiency'])
                    self.assertGreaterEqual(hit['attempts'], 5)
                    self.assertLessEqual(hit['residual'], hit['threshold'])
        for date, mode in [('2012-12-28', 'learned'), ('2020-08-11', 'unknown')]:
            with self.assertRaises(HTTPError) as error:
                self.start(date, model=mode)
            self.assertEqual(error.exception.code, 400)

    def test_archive_replay(self):
        from archive import ARCHIVE
        items = [x for x in self.request('dvw-matches')['items'] if x['id'] in ARCHIVE]
        if not items:
            self.skipTest('Optional archive not installed')
        key = items[0]['id']
        with self.assertRaises(HTTPError) as exc:
            self.start(key,model='learned')
        self.assertEqual(exc.exception.code,400)
        session = self.start(key,model='fixed')
        self.server.matches[session][2].start -= 60000
        rows = self.request('matches/'+session)['items']
        self.assertEqual(len(rows),ARCHIVE[key]['rallies'])
        self.assertEqual(rows[-1]['rally']['matchId'],ARCHIVE[key]['sha256'])
