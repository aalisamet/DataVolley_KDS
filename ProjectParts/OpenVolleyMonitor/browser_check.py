"""Local end-to-end smoke test using an isolated headless Chrome profile."""
import shutil
import subprocess
import tempfile
import threading
from pathlib import Path
from server import DEFAULT_DIR, HTTPServer, Monitor, ROOT, SimulatorClient
import os


class Check(Monitor):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path != '/check':
            return super().do_GET()
        script = (ROOT / 'browser_check.js').read_text()
        html = (ROOT / 'dist/index.html').read_text().replace('</html>', '<script>'+script+'</script></html>')
        self.reply(html.encode(), 200, 'text/html')


def main():
    chrome = shutil.which('google-chrome') or shutil.which('chromium')
    if not chrome:
        raise SystemExit('Chrome veya Chromium gerekli')
    with HTTPServer(('127.0.0.1', 0), Check) as server, tempfile.TemporaryDirectory() as profile:
        server.matches = {}
        server.dvw_dir = Path(os.environ.get('DVW_DIR', DEFAULT_DIR))
        server.client = SimulatorClient(os.environ.get('OV_SIMULATOR', 'http://127.0.0.1:8080'))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        result = subprocess.run([chrome, '--headless', '--disable-gpu', '--no-first-run',
                                 '--disable-background-networking', '--user-data-dir='+profile,
                                 '--virtual-time-budget=90000', '--dump-dom',
                                 f'http://127.0.0.1:{server.server_port}/check'],
                                capture_output=True, timeout=45)
        server.shutdown()
        if b'<title>PASS</title>' not in result.stdout:
            raise RuntimeError(result.stdout[:650].decode(errors='replace') + result.stderr[-300:].decode(errors='replace'))
        print('Chrome PASS')


if __name__ == '__main__':
    main()
