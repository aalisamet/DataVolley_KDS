"""Prefix-only match context. Positions are setter rotations, never court coordinates."""
from collections import Counter

from detectors import ATTACK_CODES
from rotation_model import sideout


def ratio(n, d):
    return n / d if d else None


def set_pairs(row):
    touches = row['touches']
    for setter, attack in zip(touches, touches[1:]):
        if (setter['skill'] == 'SET' and attack['skill'] == 'ATTACK'
                and setter['team'] == attack['team'] and setter.get('playerId')
                and attack.get('playerId') and attack.get('evaluationCode') in ATTACK_CODES):
            yield setter, attack


def coverage(rows):
    counts = Counter()
    valid = Counter()
    missing = Counter()
    pairs = rotations = 0
    for r in rows:
        rotations += sideout(r) is not None
        pairs += sum(1 for _ in set_pairs(r))
        for t in r['touches']:
            skill = t['skill']
            counts[skill] += 1
            valid[skill] += t.get('evaluationCode') in ATTACK_CODES
            missing[skill] += not t.get('playerId')
    return dict(rallies=len(rows), rotations=rotations, skills=dict(counts),
                recognizedSymbols=dict(valid), missingPlayers=dict(missing),
                paired=pairs, pairRate=ratio(pairs, counts['ATTACK']))


def duplicate_keys(rows, date, teams):
    if not rows:
        raise ValueError('Empty match')
    points = tuple((r['setNumber'], r['winnerTeam'] == 'HOME') for r in rows)
    reverse = tuple((s, not won) for s, won in points)
    return (rows[0]['matchId'], (date, tuple(sorted(t.strip().casefold() for t in teams))),
            min(points, reverse))


def windows(rows, width=10):
    current_set = rows[-1]['setNumber']
    current = [r for r in rows[-width:] if r['setNumber'] == current_set]
    previous = [r for r in rows[-2*width:-width] if r['setNumber'] == current_set]
    return current, previous, rows[:-width]


def attempts(rows, team):
    for r in rows:
        for i, t in enumerate(r['touches']):
            if t['team'] == team and t['skill'] == 'ATTACK' and t.get('evaluationCode') in ATTACK_CODES:
                yield r, i, t


def share(rows, team, player, minimum=1):
    tries = list(attempts(rows, team))
    ids = [r['sequence'] for r, _, t in tries if t.get('playerId') == player]
    unknown = sum(not t.get('playerId') for _, _, t in tries)
    return dict(start=rows[0]['sequence'] if rows else None, end=rows[-1]['sequence'] if rows else None,
                player=len(ids), team=len(tries), unknown=unknown, rallies=ids,
                rate=ratio(len(ids), len(tries)) if len(rows) >= minimum and not unknown else None)


def workload(rows, team, player):
    now, prior, past = windows(rows)
    result = dict(current=share(now, team, player, 10), previous=share(prior, team, player, 10),
                  history=share(past, team, player))
    for key in ('previous', 'history'):
        a, b = result['current']['rate'], result[key]['rate']
        result[key]['changePoints'] = None if None in (a, b) else 100 * (a - b)
    return result


def player_rotations(rows, team, player):
    groups = {str(k): Counter() for k in range(1, 7)}
    groups['unknown'] = Counter()
    for r, i, t in attempts(rows, team):
        if t.get('playerId') != player:
            continue
        pos = str(r['setterPositionBefore'].get(team))
        group = groups.get(pos, groups['unknown'])
        group['attempts'] += 1
        group[{'#': 'kills', '=': 'errors', '/': 'blocked'}.get(t['evaluationCode'], 'inPlay')] += 1
        prior = r['touches'][:i]
        initial = (r['servingTeam'] and r['servingTeam'] != team and prior
                   and prior[0]['skill'] == 'SERVE' and prior[0]['team'] != team
                   and any(x['skill'] == 'RECEPTION' for x in prior[1:])
                   and all(x['team'] == team and x['skill'] in ('RECEPTION', 'SET') for x in prior[1:]))
        group['firstAfterReception' if initial else 'other'] += 1
    return {key: dict(attempts=c['attempts'], kills=c['kills'], errors=c['errors'], blocked=c['blocked'],
                      firstAfterReception=c['firstAfterReception'], other=c['other'],
                      efficiency=ratio(c['kills'] - c['errors'] - c['blocked'], c['attempts']))
            for key, c in groups.items()}
