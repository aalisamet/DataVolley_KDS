"""Read only pinned local pilot files, never a path supplied by HTTP."""
import hashlib
import json
import time
from pathlib import Path

from check_mapping import mapped_points
from protocol import PILOT
from archive import ARCHIVE, checked_bytes, local_path, teams as archive_teams

DEFAULT_DIR = Path.home() / '.local/share/openvolley/dvw'
FILES = {f['date']: f for f in json.loads(PILOT.read_text())}
TEAMS = {
    '2012-12-28': ('ACH Volley', 'Maribor'),
    '2015-01-25': ('Braslovče', 'Nova KBM Branik'),
    '2018-04-21': ('Allianz MTV Stuttgart', 'SSC Palmberg Schwerin'),
    '2019-03-01': ('GKS Katowice', 'MKS Będzin'),
    '2020-08-11': ('Hartberg w Cup', 'UVC Graz w Cup'),
}


def verified_file(folder, key):
    if isinstance(key, str) and key in ARCHIVE:
        path = local_path(folder, key)
        try:
            checked_bytes(path, ARCHIVE[key])
        except OSError as exc:
            raise ValueError('Arşiv maçı okunamadı.') from exc
        return path
    if not isinstance(key, str) or key not in FILES:
        raise ValueError('İzinli bir maç seçin.')
    entry = FILES[key]
    path = folder / entry['source'].split('/')[-1]
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 5_000_000:
            raise ValueError('Yerel DVW dosyası eksik veya desteklenmiyor.')
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']:
            raise ValueError('DVW içeriği kayıtlı dosyayla uyuşmuyor.')
    except OSError as exc:
        raise ValueError('DVW dosyası okunamadı.') from exc
    return path


def catalog(folder):
    for key, teams in TEAMS.items():
        error = None
        try:
            verified_file(folder, key)
        except ValueError as exc:
            error = str(exc)
        yield dict(id=key, teams=teams, error=error)


    # The pilot remains available when no archive is installed.
    for key in sorted(ARCHIVE):
        if not local_path(folder,key).exists():
            continue
        try:
            path = verified_file(folder,key)
            names = [name for _,name in archive_teams(path.read_bytes())]
        except (OSError, ValueError, IndexError):
            continue
        yield dict(id=key, teams=names, error=None)


class Replay:
    def __init__(self, folder, key, interval):
        if type(interval) is not int or not 1 <= interval <= 60000:
            raise ValueError('Ralli aralığı 1–60000 ms olmalı.')
        path = verified_file(folder, key)
        try:
            self.rows = list(mapped_points(path))
        except (OSError, ValueError, IndexError) as exc:
            raise ValueError('Maç olayları doğrulanamadı.') from exc
        entry = FILES.get(key) or ARCHIVE[key]
        self.teams = TEAMS[key] if key in FILES else tuple(name for _,name in archive_teams(path.read_bytes()))
        if entry.get('warnings'):
            for row in self.rows:
                row['setterPositionBefore'] = {}
                row['rotationExclusion'] = 'archive rotation transitions unverified'
        if len(self.rows) != entry['rallies'] or self.rows[0]['matchId'] != entry['sha256']:
            raise ValueError('Maç yeniden doğrulanamadı.')
        self.interval = interval / 1000
        self.start = time.monotonic()

    def page(self, cursor):
        end = min(len(self.rows), 1 + int((time.monotonic() - self.start) / self.interval))
        return dict(items=self.rows[cursor:end], status='FINISHED' if end == len(self.rows) else 'RUNNING')
