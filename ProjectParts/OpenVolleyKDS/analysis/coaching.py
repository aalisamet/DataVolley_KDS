"""Describe existing detector results using only the observed DVW prefix."""
from context_stats import coverage, player_rotations, windows, workload


def rotation_run(history, event, evidence):
    sequences = [event['sequence']]
    if evidence['previousCusum']:
        for item in reversed(history):
            row = item['rally']
            if row['setNumber'] != event['setNumber']:
                break
            for assessment in item['analysis']['assessments']:
                e = assessment['evidence']
                if e.get('rotation') == evidence['rotation'] and e['team'] == evidence['team']:
                    sequences.append(row['sequence'])
                    if not e['previousCusum']:
                        return sequences[::-1]
    return sequences[::-1]


def describe(history, event, result):
    if history and history[-1]['rally']['matchId'] != event['matchId']:
        raise ValueError('Different match in coaching history')
    if event['sequence'] != len(history) + 1:
        raise ValueError('Non-contiguous coaching history')
    rows = [h['rally'] for h in history] + [event]
    now, _, past = windows(rows)
    entries = []
    for assessment in result['assessments']:
        e = assessment['evidence']
        team = e['team']
        player = e.get('playerId')
        kind = assessment['type']
        entry = dict(team=team, type=kind, playerId=player, rotation=e.get('rotation'),
                     active=assessment['conditionMet'])
        if assessment in result['alerts']:
            entry['alarmId'] = '/'.join(map(str, [event['matchId'], event['setNumber'], team,
                                                   kind, player or e['rotation'], event['sequence']]))
        if player:
            entry.update(share=workload(rows, team, player),
                         rotations=player_rotations(now, team, player),
                         priorRotations=player_rotations(past, team, player))
            entry['rallies'] = sorted(set(entry['share']['current']['rallies']))
            entry['triggerRange'] = [e['firstSequence'], event['sequence']]
        else:
            entry['rallies'] = rotation_run(history, event, e)
        entries.append(entry)
    previous = [s for item in history[-9:] if item['rally']['setNumber'] == event['setNumber']
                for s in item['context']['subjects'] if 'alarmId' in s]
    for entry in entries:
        entry['related'] = [dict(alarmId=other['alarmId'], type=other['type'], playerId=other['playerId'],
                                 rotation=other['rotation'], rallies=overlap)
                            for other in previous + entries if entry['active'] and 'alarmId' in other
                            and entry['team'] == other['team'] and entry['type'] != other['type']
                            and (overlap := sorted(set(entry['rallies']).intersection(other['rallies'])))]
    return dict(quality=coverage(rows), subjects=entries)
