"""Offline cross-check of pilot DVW events, independent of monitor transport."""
import argparse
import hashlib
import re
from pathlib import Path

from dvw_attacks import read_dvw, POINT, SIDE, END_SET
from inventory import section, verify_scores
from rotation_model import sideout
from train_attack import MATCHES

SKILLS = dict(S='SERVE', R='RECEPTION', A='ATTACK', B='BLOCK',
              E='SET', D='DIG', F='FREEBALL')


def mapped_points(path):
    raw = path.read_bytes()
    match_id = hashlib.sha256(raw).hexdigest()
    text = raw.decode('latin1')
    rallies = read_dvw(path)
    verify_scores(text, rallies)
    profile = section(text, 'MATCH')[0][10] if '[3MATCH]' in text else None
    roster = {team: {row[1].zfill(2) for row in section(text, key)}
              for team, key in [('HOME', 'PLAYERS-H'), ('AWAY', 'PLAYERS-V')]}
    score = dict(HOME=0, AWAY=0)
    contacts = []
    index = 0
    for row in section(text, 'SCOUT'):
        code = row[0].strip()
        if END_SET.fullmatch(code):
            if contacts:
                raise ValueError('Unassigned contacts at set boundary')
            score = dict(HOME=0, AWAY=0)
        elif re.match(r'^[*a]\d\d', code):
            if len(code) < 4 or code[3] not in SKILLS:
                raise ValueError(f'{path.name}: unsupported skill at point {index+1}')
            team = SIDE[code[0]]
            jersey = code[1:3]
            contacts.append(dict(team=team, playerId=jersey if jersey in roster[team] else None,
                                 skill=SKILLS[code[3]], evaluationCode=code[5:6] or None))
            if code[3] in ('S', 'A') and code[10:11] in set('123456789'):
                if code[3] == 'S' or profile == 'Z':
                    contacts[-1]['endZone'] = int(code[10])
                elif profile == 'C':
                    contacts[-1]['endCone'] = int(code[10])
        elif point := POINT.fullmatch(code):
            r = rallies[index]
            index += 1
            before = score.copy()
            score[r['winnerTeam']] += 1
            if list(score.values()) != list(map(int, point.groups()[1:])):
                raise ValueError(f'{path.name}: point {index} disagrees with score')
            attacks = [{k: c[k] for k in ('team', 'playerId', 'skill', 'evaluationCode')}
                       for c in contacts if c['skill'] == 'ATTACK']
            if attacks != r['touches']:
                raise ValueError(f'{path.name}: attack profile or roster mismatch at point {index}')
            reason = None
            if not r['servingTeam']:
                reason = 'missing or conflicting service'
            elif sideout(r) is None:
                reason = 'unknown receiving rotation'
            yield dict(r, source='DATAVOLLEY', matchId=match_id, rallyId=f'{match_id}:{index}',
                       rallyNumberInSet=sum(score.values()), scoreBefore=before, scoreAfter=score.copy(),
                       rotationExclusion=reason, touches=contacts)
            contacts = []
    if contacts or index != len(rallies):
        raise ValueError('Unmatched scout rows')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    folder = parser.parse_args().folder
    for date, name in MATCHES:
        rows = list(mapped_points(folder / name))
        print(date, len(rows), 'points', sum(len(r['touches']) for r in rows), 'contacts',
              [(r['sequence'], r['rotationExclusion']) for r in rows if r['rotationExclusion']])
