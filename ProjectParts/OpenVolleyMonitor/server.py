"""Local viewer for the Java simulator and its Python analysis."""
import argparse
import json
import sys
import uuid
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.error import URLError
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / 'OpenVolleyKDS' / 'analysis'))
from analyze import SimulatorClient
from detectors import MatchAnalyzer
from replay import DEFAULT_DIR, Replay, catalog, verified_file, FILES, TEAMS
from roster import pilot_pair
from archive import history

from pilot_models import engine_for
from coaching import describe

ASSETS = {'/': ('index.html', 'text/html'), '/app.js': ('app.js', 'application/javascript'),
          '/style.css': ('style.css', 'text/css')}


class Monitor(BaseHTTPRequestHandler):
    def reply(self, body, status=200, content_type='application/json'):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type', f'{content_type}; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path != '/matches':
            return self.reply({'error': 'Bilinmeyen adres'}, 404)
        try:
            size = int(self.headers.get('Content-Length', 0))
            if not 0 < size <= 4096:
                raise ValueError('Geçersiz istek boyutu')
            config = json.loads(self.rfile.read(size))
            if not isinstance(config, dict):
                raise ValueError('Geçersiz maç isteği.')
            replay = None
            engine = MatchAnalyzer()
            mode = config.pop('model', 'demo')
            if config.get('source') == 'DATAVOLLEY':
                if set(config) != {'source', 'pilotId', 'intervalMs'}:
                    raise ValueError('Yalnız maç kimliği ve ralli aralığı kabul edilir.')
                key = config['pilotId']
                replay = Replay(self.server.dvw_dir, key, config['intervalMs'])
                engine = engine_for(self.server.dvw_dir, key, mode)
                replay.start = time.monotonic()
                teams = {side: {'name': name} for side, name in zip(('HOME', 'AWAY'), replay.teams)}
                match = dict(matchId=uuid.uuid4().hex, source='DATAVOLLEY', teams=teams, pilotId=key)
            elif config.get('source', 'SIMULATOR') == 'SIMULATOR':
                if mode != 'demo':
                    raise ValueError('Simülasyon yalnız demo modeli kullanır.')
                home, away = config.get('homeTeamId','MAVI'), config.get('awayTeamId','KIRMIZI')
                allowed = ('MAVI','KIRMIZI','YESIL')
                if home not in allowed or away not in allowed or home == away:
                    raise ValueError('İki farklı hayali takım seçin.')
                match = self.server.client.start(config['scenario'], int(config['seed']),
                                                 int(config['intervalMs']), home, away)
            else:
                raise ValueError('Bilinmeyen veri kaynağı.')
        except (ValueError, TypeError, KeyError) as exc:
            return self.reply({'error': str(exc)}, 400)
        except URLError as exc:
            return self.reply({'error': f'Simülatör isteği başarısız: {exc.reason}'}, 502)
        match['model'] = dict(id=mode, version=1, window=engine.window.maxlen, minAttempts=5,
                              calibration=getattr(engine, 'calibration_date', None))
        self.server.matches[match['matchId']] = (engine, [], replay)
        self.reply(match, 201)

    def dashboard_html(self):
        rows = list(history(self.server.dvw_dir))
        pilots = []
        for key, item in FILES.items():
            try:
                path = verified_file(self.server.dvw_dir,key)
                squads = pilot_pair(path,key,item['sha256'])
            except (ValueError, OSError, IndexError):
                continue
            pilots.append(dict(id=key,date=key,teams=[
                dict(code=f'pilot-{key}-{i}',name=name,squad=squads[i])
                for i,name in enumerate(TEAMS[key])]))
        encoded = json.dumps(rows, separators=(',', ':')).replace('<', r'\u003c')
        study = (ROOT.parent / 'OpenVolleyKDS/reports/controlled.json').read_text()
        return ((ROOT / 'dist/index.html').read_text()
                .replace('<!--STUDY-->', study.replace('<', r'\u003c'))
                .replace('<!--PILOTS-->', json.dumps(pilots).replace('<', r'\u003c'))
                .replace('<!--ARCHIVE-->', encoded))

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path == '/dvw-matches':
            return self.reply({'items': list(catalog(self.server.dvw_dir))})
        if url.path == '/':
            return self.reply(self.dashboard_html().encode(), content_type='text/html')
        if url.path in ASSETS:
            filename, kind = ASSETS[url.path]
            return self.reply((ROOT / 'dist' / filename).read_bytes(), content_type=kind)
        if not url.path.startswith('/matches/'):
            return self.reply({'error': 'Bilinmeyen adres'}, 404)
        match_id = url.path.removeprefix('/matches/')
        session = self.server.matches.get(match_id)
        if session is None:
            return self.reply({'error': 'Bu maçı izleme ekranından başlatın'}, 404)
        try:
            after = int(parse_qs(url.query).get('after', ['0'])[0])
            engine, history, replay = session
            if not 0 <= after <= engine.cursor:
                raise ValueError('Geçersiz cursor')
            page = replay.page(engine.cursor) if replay else self.server.client.page(match_id, engine.cursor)
            for event in page['items']:
                assessment = engine.process(event)
                if assessment is not None:
                    item = {'rally': event, 'analysis': assessment}
                    if replay:
                        item['context'] = describe(history, event, assessment)
                    history.append(item)
        except ValueError as exc:
            return self.reply({'error': str(exc)}, 400)
        except URLError as exc:
            return self.reply({'error': f'Ralli akışı okunamadı: {exc.reason}'}, 502)
        status = 'FINISHED' if not page['items'] and page['status'] == 'FINISHED' else 'RUNNING'
        self.reply({'items': history[after:], 'nextAfter': engine.cursor, 'status': status})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8090)
    parser.add_argument('--simulator', default='http://127.0.0.1:8080')
    parser.add_argument('--dvw-dir', type=Path, default=DEFAULT_DIR)
    args = parser.parse_args()
    with HTTPServer(('127.0.0.1', args.port), Monitor) as server:
        server.client = SimulatorClient(args.simulator)
        server.matches = {}
        server.dvw_dir = args.dvw_dir
        print(f'İzleme ekranı http://127.0.0.1:{server.server_port}', flush=True)
        server.serve_forever()


if __name__ == '__main__':
    main()
