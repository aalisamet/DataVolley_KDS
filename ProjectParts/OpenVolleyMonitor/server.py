"""Local viewer for the Java simulator and its Python analysis."""
import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.error import URLError
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / 'OpenVolleyKDS' / 'analysis'))
from analyze import SimulatorClient
from detectors import MatchAnalyzer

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
            match = self.server.client.start(config['scenario'], int(config['seed']), int(config['intervalMs']))
        except (ValueError, TypeError, KeyError) as exc:
            return self.reply({'error': str(exc)}, 400)
        except URLError as exc:
            return self.reply({'error': f'Simülatör isteği başarısız: {exc.reason}'}, 502)
        self.server.matches[match['matchId']] = (MatchAnalyzer(), [])
        self.reply(match, 201)

    def do_GET(self):
        url = urlsplit(self.path)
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
            engine, history = session
            if not 0 <= after <= engine.cursor:
                raise ValueError('Geçersiz cursor')
            page = self.server.client.page(match_id, engine.cursor)
            for event in page['items']:
                assessment = engine.process(event)
                if assessment is not None:
                    history.append({'rally': event, 'analysis': assessment})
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
    args = parser.parse_args()
    with HTTPServer(('127.0.0.1', args.port), Monitor) as server:
        server.client = SimulatorClient(args.simulator)
        server.matches = {}
        print(f'İzleme ekranı http://127.0.0.1:{server.server_port}', flush=True)
        server.serve_forever()


if __name__ == '__main__':
    main()
