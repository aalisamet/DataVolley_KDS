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


def distribution(rows, team, player):
    """Share of each identified setter's paired attacks sent to this player."""
    current, previous, _ = windows(rows)
    team_attacks = sum(1 for _ in attempts(rows, team))
    paired = sum(s['team'] == team for r in rows for s, _ in set_pairs(r))
    rate = ratio(paired, team_attacks)
    base = dict(paired=paired, attempts=team_attacks, rate=rate,
                sensitivity={str(t): rate is not None and 100*rate >= t for t in (70, 80, 90)})
    if not base['sensitivity']['80']:
        return dict(base, reason='Eşleşen pas oranı %80 sınırının altında veya hücum yok.', setters=[])
    if len(previous) != 10:
        return dict(base, reason='Aynı sette iki tam pencere gerekiyor.', setters=[])

    def tally(window):
        hits, totals = Counter(), Counter()
        refs = {}
        for row in window:
            for setter, attack in set_pairs(row):
                if setter['team'] != team:
                    continue
                key = setter['playerId']
                totals[key] += 1
                if attack['playerId'] == player:
                    hits[key] += 1
                    refs.setdefault(key, []).append(row['sequence'])
        return {k: dict(n=hits[k], d=d, rallies=refs.get(k, [])) for k, d in totals.items()}

    now, old = tally(current), tally(previous)
    setters = [dict(setter=k, current=now[k], previous=old[k]) for k in sorted(now.keys() & old.keys())]
    return dict(base, setters=setters, reason=None if setters else 'İki pencerede ortak pas veren yok.')


def reception_chains(rows, team, player=None):
    """Follow the first possession only. Preserve raw evaluation symbols."""
    excluded = Counter()
    chains = []
    for row in rows:
        if row['servingTeam'] == team:
            continue
        contacts = row['touches']
        if not row['servingTeam'] or not contacts or contacts[0]['skill'] != 'SERVE':
            excluded['unknown'] += 1
            continue
        serve = contacts[0]
        if serve['evaluationCode'] in ('#', '='):
            excluded['ace' if serve['evaluationCode'] == '#' else 'serveError'] += 1
            continue
        if len(contacts) < 2 or contacts[1]['team'] != team or contacts[1]['skill'] != 'RECEPTION':
            excluded['noReception'] += 1
            continue
        reception = contacts[1]
        if reception['evaluationCode'] == '=':
            excluded['receptionError'] += 1
            continue
        i = 2
        setter = None
        if len(contacts) > i and contacts[i]['team'] == team and contacts[i]['skill'] == 'SET':
            setter = contacts[i]
            i += 1
        if len(contacts) <= i or contacts[i]['team'] != team:
            excluded['interrupted'] += 1
            continue
        attack = contacts[i]
        if attack['skill'] != 'ATTACK':
            excluded['freeball' if attack['skill'] == 'FREEBALL' else 'interrupted'] += 1
            continue
        if player and attack['playerId'] != player:
            excluded['otherPlayer'] += 1
            continue
        chains.append(dict(sequence=row['sequence'], receiver=reception.get('playerId'),
                           reception=reception.get('evaluationCode'), setter=setter and setter.get('playerId'),
                           attacker=attack.get('playerId'), outcome=attack.get('evaluationCode')))
    return dict(chains=chains, missingSet=sum(c['setter'] is None for c in chains), excluded=dict(excluded))


def serve_distribution(rows, team):
    servers = {}
    missing = 0
    for r in rows:
        if not r['servingTeam']:
            missing += 1
            continue
        if r['servingTeam'] == team:
            continue
        ts = r['touches']
        if (not ts or ts[0]['skill'] != 'SERVE' or ts[0]['team'] != r['servingTeam']
                or not ts[0].get('playerId') or sum(t['skill']=='SERVE' for t in ts) != 1):
            missing += 1
            continue
        serve = ts[0]
        item = servers.setdefault(serve['playerId'], dict(rallies=[], errors=0, aces=0, unknown=0,
                                                         receivers=Counter(), zones=Counter(), noZone=0))
        item['rallies'].append(r['sequence'])
        if serve.get('endZone') in range(1, 10):
            item['zones'][str(serve['endZone'])] += 1
        else:
            item['noZone'] += 1
        if serve['evaluationCode'] == '=':
            item['errors'] += 1
            continue
        item['aces'] += serve['evaluationCode'] == '#'
        if len(ts)>1 and ts[1]['skill']=='RECEPTION' and ts[1]['team']==team and ts[1].get('playerId'):
            item['receivers'][ts[1]['playerId']] += 1
        else:
            item['unknown'] += 1
    return dict(servers=servers, missing=missing)


def block_evidence(rows, team, player=None):
    count = 0
    links = dict(confirmed=[], continued=[], conflicting=[], unpaired=[], otherBlock=[])
    for r, i, attack in attempts(rows, team):
        if player and attack.get('playerId') != player:
            continue
        count += 1
        seq = r['sequence']
        ts = r['touches']
        following = ts[i+1] if i+1 < len(ts) else None
        has_block = following and following['skill'] == 'BLOCK' and following['team'] != team
        if not has_block:
            if attack['evaluationCode'] == '/':
                links['unpaired'].append(seq)
            continue
        blocked = attack['evaluationCode'] == '/'
        if blocked and following.get('evaluationCode') == '#' and r['winnerTeam'] != team and i+2 == len(ts):
            links['confirmed'].append(seq)
        elif blocked or following.get('evaluationCode') == '#':
            links['conflicting'].append(seq)
        elif i+2 < len(ts) and attack['evaluationCode'] in ('!', '+', '-'):
            links['continued'].append(seq)
        else:
            links['otherBlock'].append(seq)
    return dict(links, attempts=count, rate=ratio(len(links['confirmed']), count))
