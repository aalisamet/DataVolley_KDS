"""Verify pinned pilot files and report coverage without publishing raw DVW."""
import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from dvw_attacks import read_dvw, POINT, SERVE, SIDE
from rotation_model import sideout

REPORTS = Path(__file__).resolve().parent.parent / 'reports'


def section(text, name):
    marker = '[3' + name + ']'
    if marker not in text:
        raise ValueError(f'Missing {marker}')
    return [line.split(';') for line in text.split(marker, 1)[1].split('\n[', 1)[0].splitlines()
            if line.strip()]


def check_digest(data, expected, seen):
    digest = hashlib.sha256(data).hexdigest()
    if digest in seen:
        raise ValueError('Duplicate DVW')
    if digest != expected:
        raise ValueError('DVW SHA-256 mismatch')
    seen.add(digest)


def verify_scores(text, rallies):
    totals = Counter()
    wins = Counter()
    for r in rallies:
        totals[r['setNumber'], r['winnerTeam']] += 1
    scores = []
    for i in sorted({r['setNumber'] for r in rallies}):
        pair = [totals[i, team] for team in SIDE.values()]
        scores.append(pair)
        wins['HOME' if pair[0] > pair[1] else 'AWAY'] += 1
    declared = [[int(n) for n in row[4].split('-')] for row in section(text, 'SET')
                if row[4].strip()]
    if scores != declared or [wins[t] for t in SIDE.values()] != [int(t[2]) for t in section(text, 'TEAMS')[:2]]:
        raise ValueError('Set or match totals disagree with scout points')
    return scores


def inspect(path, entry, seen):
    raw = path.read_bytes()
    check_digest(raw, entry['sha256'], seen)
    text = raw.decode('latin1')
    rallies = read_dvw(path)
    scores = verify_scores(text, rallies)
    roster = {side: {int(row[1]) for row in section(text, 'PLAYERS-' + ('H' if side == 'HOME' else 'V'))}
              for side in SIDE.values()}
    counts = Counter()
    excluded = []
    services = []
    received = False
    seq = 0
    for row in section(text, 'SCOUT'):
        code = row[0].strip()
        if SERVE.match(code):
            services.append(code)
        if re.match(r'^[*a]\d\d[AR]', code):
            skill = code[3]
            counts[skill] += 1
            counts[skill + '_roster'] += int(code[1:3]) in roster[SIDE[code[0]]]
            counts[skill + '_rated'] += code[5:6] in set('#=/+!-')
            for index, label in [(9, '_start'), (10, '_end')]:
                counts[skill + label] += code[index:index+1] in set('123456789')
            if skill == 'R':
                received = True
        if POINT.fullmatch(code):
            rally = rallies[seq]
            seq += 1
            counts['reception_rallies'] += received
            counts['served'] += rally['servingTeam'] is not None
            if sideout(rally) is None:
                reason = ('missing serve' if not services else 'ambiguous or inconsistent serve'
                          if not rally['servingTeam'] else 'missing receiver rotation')
                excluded.append([seq, reason])
            services, received = [], False
    attacks = sum(len(r['touches']) for r in rallies)
    if seq != entry['rallies'] or attacks != counts['A_rated'] or seq-len(excluded) != entry['eligible']:
        raise ValueError(f'{path.name}: pilot counts changed')
    league = section(text, 'MATCH')[0][3].encode('latin1').decode('cp1250')
    return dict(**entry, competition=league, sets=scores, counts=dict(counts),
                excluded_rotation=excluded, excluded_attacks=counts['A']-attacks)


def inventory(folder):
    seen = set()
    files = json.loads((REPORTS / 'rotation_model_results.json').read_text())['files']
    return [inspect(folder / f['source'].split('/')[-1], f, seen) for f in files]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    print(json.dumps(inventory(parser.parse_args().folder), ensure_ascii=False, indent=2))
