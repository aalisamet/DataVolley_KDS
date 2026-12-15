"""Read attack events and completed-point boundaries from validated indoor DVW files."""
import re
from collections import Counter
from pathlib import Path

ATTACK = re.compile(r'^([*a])(\d{2})A.[#=/+!\-]')
SERVE = re.compile(r'^([*a])\d{2}S')
POINT = re.compile(r'^([*a])p(\d{2}):(\d{2})$')
END_SET = re.compile(r'^\*\*(\d+)set$')
SIDE = {'*': 'HOME', 'a': 'AWAY'}


def read_dvw(path):
    path = Path(path)
    raw = path.read_bytes().decode('latin-1')
    if raw.count('[3SCOUT]') != 1:
        raise ValueError(f'{path.name}: expected one [3SCOUT] section')
    rows = raw.split('[3SCOUT]', 1)[1].splitlines()
    rallies, touches = [], []
    set_number, scores = 1, (0, 0)
    sets_won = Counter()
    serve_context = set()
    previous_winner = None
    for row in rows:
        fields = row.split(';')
        code = fields[0].strip()
        if code.startswith('['):
            break
        attack = ATTACK.match(code)
        service = SERVE.match(code)
        point = POINT.fullmatch(code)
        end = END_SET.fullmatch(code)
        if re.match(r'^[*a]\d{2}A', code) and not attack:
            raise ValueError(f'{path.name}: unsupported attack evaluation before point {len(rallies)+1}')
        if attack:
            side, player = attack.groups()
            touches.append(dict(team=SIDE[side], playerId=player, skill='ATTACK', evaluationCode=code[5]))
        elif service:
            positions = tuple(int(v) if v in '123456' and len(v) == 1 else None
                              for v in (fields[9:11] + ['', ''])[:2])
            serve_context.add((SIDE[service[1]], positions))
        elif point:
            side, home, away = point.groups()
            score = (int(home), int(away))
            winner = SIDE[side]
            expected = (scores[0] + (winner == 'HOME'), scores[1] + (winner == 'AWAY'))
            if max(sets_won.values(), default=0) >= 3:
                raise ValueError(f'{path.name}: point after completed match')
            if score != expected:
                raise ValueError(f'{path.name}: invalid score sequence in set {set_number}: {scores} → {score}')
            serving, positions = next(iter(serve_context)) if len(serve_context) == 1 else (None, (None, None))
            if previous_winner is not None and serving != previous_winner:
                serving, positions = None, (None, None)
            rallies.append(dict(sequence=len(rallies)+1, setNumber=set_number,
                                servingTeam=serving, winnerTeam=winner,
                                setterPositionBefore=dict(zip(('HOME', 'AWAY'), positions)), touches=touches))
            scores, touches, previous_winner = score, [], winner
            serve_context.clear()
        elif end:
            if int(end[1]) != set_number or max(scores) < (15 if set_number == 5 else 25) or abs(scores[0] - scores[1]) < 2:
                raise ValueError(f'{path.name}: invalid completed set {set_number}')
            sets_won['HOME' if scores[0] > scores[1] else 'AWAY'] += 1
            set_number += 1
            scores, touches, previous_winner = (0, 0), [], None
            serve_context.clear()
    if scores != (0, 0) or max(sets_won.values(), default=0) != 3 or not rallies:
        raise ValueError(f'{path.name}: incomplete match')
    return rallies
