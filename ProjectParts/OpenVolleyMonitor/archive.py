"""Local research replays. The chronological training manifest stays immutable."""
import hashlib
import json
from functools import lru_cache
from pathlib import Path
from urllib.parse import unquote

from check_mapping import mapped_points
from roster import roster_pair
from inventory import REPORTS, section

MANIFEST = json.loads((REPORTS / 'v2-candidates.json').read_text())
ARCHIVE = {}
for candidate in MANIFEST:
    audit = candidate['audit']
    if 'counts' not in audit:
        continue
    key = audit['date'] + '-' + audit['sha256'][:12]
    if key in ARCHIVE:
        raise ValueError('Conflicting research match IDs')
    ARCHIVE[key] = dict(sha256=audit['sha256'], rallies=audit['counts']['rallies'],
                        group=candidate['group'], warnings=audit['counts']['rotationWarnings'],
                        source=Path(candidate['repo']) / Path(unquote(candidate['source'])).name)


def checked_bytes(path, entry):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 5_000_000:
        raise ValueError('Arşiv dosyası eksik veya desteklenmiyor.')
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != entry['sha256']:
        raise ValueError('Arşiv içeriği kayıtlı dosyayla uyuşmuyor.')
    return raw


def local_path(folder, key):
    if not isinstance(key, str) or key not in ARCHIVE:
        raise ValueError('Bilinmeyen arşiv maçı.')
    return folder / 'archive' / (ARCHIVE[key]['sha256'] + '.dvw')


def teams(raw):
    home, away = section(raw.decode('latin1'), 'TEAMS')
    return [(t[0].strip(), t[1].strip()) for t in (home, away)]


def metrics(rows, side):
    touches = [(r['sequence'], t) for r in rows for t in r['touches'] if t['team'] == side]
    result = {}
    for key, skill, symbol in [('reception','RECEPTION','='), ('serve','SERVE','='),
                               ('attack','ATTACK','='), ('blocked','ATTACK','/')]:
        valid = [(n,t) for n,t in touches if t['skill']==skill and
                 t.get('evaluationCode') in ('#','=','/','+','-','!')]
        errors = [n for n,t in valid if t['evaluationCode']==symbol]
        result[key] = [len(errors), len(valid), errors]
    return result


def reception_splits(rows, side):
    groups = {str(i): [0,0,[]] for i in range(1,7)}
    for row in rows:
        group = groups.get(str(row['setterPositionBefore'].get(side)))
        if group is None or row['servingTeam'] not in ('HOME','AWAY') or row['servingTeam']==side:
            continue
        for t in row['touches']:
            if (t['team']==side and t['skill']=='RECEPTION' and
                    t.get('evaluationCode') in ('#','=','/','+','-','!')):
                group[1] += 1
                if t['evaluationCode']=='=':
                    group[0] += 1
                    group[2].append(row['sequence'])
    return groups


@lru_cache(maxsize=200)
def summary(path, key):
    # Caller checks the pinned digest on every listing, including cache hits.
    entry = ARCHIVE[key]
    raw = checked_bytes(path,entry)
    names = teams(raw)
    rows = list(mapped_points(path))
    if not rows or len(rows) != entry['rallies'] or rows[0]['matchId'] != entry['sha256']:
        raise ValueError('Arşiv özeti doğrulanamadı.')
    clubs = [entry['group']+'-'+code for code,_ in names]
    squads = roster_pair(raw,rows,clubs,key)
    return dict(id=key, date=key[:10], group=entry['group'], warnings=entry['warnings'],
                teams=[dict(squad=squad, code=entry['group']+'-'+code, name=name, stats=metrics(rows, side), zones=service_zones(rows,side),
                            rotations={} if entry['warnings'] else reception_splits(rows, side))
                       for (code,name),side,squad in zip(names, ('HOME','AWAY'), squads)])


def history(folder):
    for key,entry in sorted(ARCHIVE.items()):
        path = local_path(folder,key)
        try:
            checked_bytes(path,entry)
            yield summary(path,key)
        except (OSError, ValueError, IndexError):
            continue


def install(source, folder):
    target = folder / 'archive'
    target.mkdir(mode=0o700, parents=True, exist_ok=True)
    installed = 0
    for key,entry in ARCHIVE.items():
        path = local_path(folder,key)
        if not path.exists():
            data = checked_bytes(source / entry['source'],entry)
            with path.open('xb') as output:
                output.write(data)
        checked_bytes(path,entry)
        installed += 1
    return installed


def prior_matches(records, code, cutoff):
    """Only earlier dates. Multiple fixtures on the same day have no known order."""
    from datetime import date
    limit = date.fromisoformat(cutoff)
    return sorted((r for r in records if date.fromisoformat(r['date']) < limit
                   and any(t['code']==code for t in r['teams'])), key=lambda r:(r['date'],r['id']))


def service_zones(rows, side):
    """Incoming serves. Count only immediate, same-possession receptions."""
    cells = {str(i):dict(serves=[], receptions=[], errors=[]) for i in range(1,10)}
    excluded = dict(noZone=0, serveError=0, untouchedAce=0, missing=0, unknown=0)
    for row in rows:
        ts = row['touches']
        if not ts or ts[0]['skill']!='SERVE' or ts[0]['team']==side:
            continue
        serve = ts[0]
        cell = cells.get(str(serve.get('endZone')))
        if cell is None:
            excluded['noZone'] += 1
            continue
        n = row['sequence']
        cell['serves'].append(n)
        if serve.get('evaluationCode')=='=':
            excluded['serveError'] += 1
        elif len(ts)<2 or ts[1]['team']!=side or ts[1]['skill']!='RECEPTION':
            excluded['untouchedAce' if serve.get('evaluationCode')=='#' else 'missing'] += 1
        elif ts[1].get('evaluationCode') not in ('#','=','/','+','-','!'):
            excluded['unknown'] += 1
        else:
            cell['receptions'].append(n)
            if ts[1]['evaluationCode']=='=':
                cell['errors'].append(n)
    return dict(cells=cells, excluded=excluded)
