"""Recompute V2.02 coverage for local candidates without loading them into V1."""
import argparse
import hashlib
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote

from check_mapping import mapped_points
from inventory import section
from rotation_model import sideout


def summarize(path, group, seen):
    raw = path.read_bytes()
    data = raw.decode('latin1')
    header = section(data, 'MATCH')[0]
    date = datetime.strptime(header[0], '%m/%d/%Y' if group == 'US' else '%d/%m/%Y').date()
    teams = sorted(t[1].strip().casefold() for t in section(data, 'TEAMS'))
    result = dict(date=str(date), sha256=hashlib.sha256(raw).hexdigest(),
                  season=header[2], profileFields=header[10:12])
    try:
        rows = list(mapped_points(path))
    except ValueError as exc:
        result['excluded'] = str(exc).removeprefix(path.name + ': ')
        return result
    points = ''.join('1' if r['winnerTeam'] == 'HOME' else '0' for r in rows)
    canonical = min(points, points.translate(str.maketrans('10', '01')))
    keys = [('hash', result['sha256']), ('points', canonical), ('fixture', date, *teams)]
    if any(k in seen for k in keys):
        result['excluded'] = 'possible duplicate'
        return result
    for r in rows:
        x, y = sorted(r['scoreBefore'].values())
        if y >= (15 if r['setNumber'] == 5 else 25) and y-x >= 2:
            result['excluded'] = 'point after winning set score'
            return result
    seen.update(keys)
    counts = Counter(rallies=len(rows), rotation=0, setAttack=0, receptionSetAttack=0,
                     blocked=0, blockedPair=0, serveZone=0, attackZone=0, attackCone=0)
    counts['rotationTransitions'] = counts['rotationWarnings'] = 0
    for a, b in zip(rows, rows[1:]):
        if a['setNumber'] != b['setNumber']:
            continue
        for team in ('HOME', 'AWAY'):
            x, y = (r['setterPositionBefore'][team] for r in (a, b))
            if x and y:
                turns = a['servingTeam'] != team and a['winnerTeam'] == team
                counts['rotationTransitions'] += 1
                counts['rotationWarnings'] += y != ((x-2) % 6+1 if turns else x)
    for r in rows:
        ts = r['touches']
        counts['rotation'] += sideout(r) is not None
        for i, t in enumerate(ts):
            counts[t['skill']] += 1
            if t['skill'] == 'SERVE':
                counts['serveZone'] += 'endZone' in t
            if t['skill'] != 'ATTACK':
                continue
            counts['attackZone'] += 'endZone' in t
            counts['attackCone'] += 'endCone' in t
            if i and ts[i-1]['skill'] == 'SET' and ts[i-1]['team'] == t['team'] and ts[i-1]['playerId']:
                counts['setAttack'] += 1
                if (i == 3 and ts[0]['skill'] == 'SERVE' and ts[0]['team'] != t['team']
                        and ts[1]['skill'] == 'RECEPTION' and ts[1]['team'] == t['team']
                        and ts[1]['playerId']):
                    counts['receptionSetAttack'] += 1
            if t['evaluationCode'] == '/':
                counts['blocked'] += 1
                if i+1 < len(ts) and ts[i+1]['skill'] == 'BLOCK' and ts[i+1]['team'] != t['team']:
                    counts['blockedPair'] += 1
    result['counts'] = dict(counts)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    manifest = json.loads((Path(__file__).parent / 'v2-candidates.json').read_text())
    seen = set()
    for f in manifest:
        name = Path(unquote(f['source'])).name
        measured = summarize(args.folder / f['repo'] / name, f['group'], seen)
        if measured != f['audit']:
            raise ValueError('Changed file or mapping: ' + name)
    print(len(manifest), 'candidate checks reproduced')


if __name__ == '__main__':
    main()
