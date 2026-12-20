"""Retrospective local roster summaries. Never used as detector inputs."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from inventory import section
from check_mapping import mapped_points


def profiles(lines, rows, side, club, match):
    shirts = Counter(r[1].strip().zfill(2) for r in lines if len(r)>1)
    codes = Counter(r[8].strip() for r in lines if len(r)>8)
    players = {}
    for line in lines:
        if len(line)<2:
            continue
        shirt = line[1].strip().zfill(2)
        if not shirt.isdigit() or shirts[shirt]!=1:
            continue
        code, last, first = (v.strip() for v in (line+['']*11)[8:11])
        linked = bool(code and first and last and codes[code]==1)
        identity = (club,code,last.casefold(),first.casefold()) if linked else (club,match,shirt)
        key = sha256(repr(identity).encode()).hexdigest()[:24]
        players[shirt] = dict(key=key, shirt=shirt, name=(first+' '+last).strip(),
                              linked=linked, attempts=0, kills=0, errors=0, blocks=0,
                              serves=0, serveErrors=0, receptions=0, receptionErrors=0, refs=[])
    total = 0
    for row in rows:
        for t in row['touches']:
            if t['team']!=side or t['evaluationCode'] not in ('#','=','/','+','!','-'):
                continue
            skill, result = t['skill'], t['evaluationCode']
            total += skill=='ATTACK'
            p = players.get(t['playerId'])
            if p is None:
                continue
            if skill=='ATTACK':
                p['attempts'] += 1
                p['kills'] += result=='#'
                p['errors'] += result=='='
                p['blocks'] += result=='/'
                if result in ('=','/'):
                    p['refs'].append(row['sequence'])
            elif skill=='SERVE':
                p['serves'] += 1
                p['serveErrors'] += result=='='
            elif skill=='RECEPTION':
                p['receptions'] += 1
                p['receptionErrors'] += result=='='
    return dict(total=total, players=list(players.values()))


def roster_pair(raw, rows, clubs, match):
    text = raw.decode('latin1')
    return [profiles(section(text,'PLAYERS-'+letter),rows,side,club,match)
            for letter,side,club in zip('HV',('HOME','AWAY'),clubs)]


@lru_cache(maxsize=5)
def pilot_pair(path, key, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest()!=digest:
        raise ValueError('Pilot değişti.')
    rows = list(mapped_points(path))
    return roster_pair(raw,rows,['pilot-'+key+'-'+str(i) for i in range(2)],key)
