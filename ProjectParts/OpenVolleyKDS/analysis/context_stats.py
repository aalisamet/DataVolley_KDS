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
