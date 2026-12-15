"""Reproduce the contextual replay audit without storing raw events."""
import json
import os
from pathlib import Path

from server import DEFAULT_DIR
from coaching import describe
from pilot_models import engine_for
from protocol import TEST_DATES
from replay import FILES, Replay


def audit(folder, date, mode):
    engine = engine_for(folder, date, mode)
    baseline = engine_for(folder, date, mode)
    history, seen = [], {}
    stats = dict(date=date, mode=mode, rotations=0, players=0, explained=0,
                 unexplained=0, duplicates=0, links=0, invalidLinks=0, changed=0)
    for row in Replay(folder, date, 1).rows:
        expected = baseline.process(row)
        result = engine.process(row)
        context = describe(history, row, result)
        history.append(dict(rally=row, analysis=result, context=context))
        stats['changed'] += result != expected
        alarms = [s for s in context['subjects'] if 'alarmId' in s]
        if len(alarms) != len(expected['alerts']):
            raise ValueError('Alarm count mismatch')
        for s in alarms:
            stats['players' if s['playerId'] else 'rotations'] += 1
            stats['duplicates'] += s['alarmId'] in seen
            seen[s['alarmId']] = (row, s)
            ok = s['guidance']['review'] and s['rallies'] and all(
                0 < n <= row['sequence'] and history[n-1]['rally']['setNumber'] == row['setNumber']
                for n in s['rallies'])
            stats['explained' if ok else 'unexplained'] += 1
        for s in context['subjects']:
            for link in s['related']:
                stats['links'] += 1
                old, other = seen[link['alarmId']]
                shared = sorted(set(s['rallies']) & set(other['rallies']))
                stats['invalidLinks'] += not (shared and shared == link['rallies']
                    and old['setNumber'] == row['setNumber'] and s['team'] == other['team']
                    and s['type'] != other['type'] and s['active']
                    and 0 <= row['sequence'] - old['sequence'] < 10)
    return stats


if __name__ == '__main__':
    folder = Path(os.environ.get('DVW_DIR', DEFAULT_DIR))
    reports = [audit(folder, date, mode) for date in FILES
               for mode in (('fixed','learned','likelihood') if date in TEST_DATES else ('fixed',))]
    if any(r[key] for r in reports for key in ('changed','unexplained','duplicates','invalidLinks')):
        raise SystemExit('Context audit failed')
    print(json.dumps(reports, indent=2))
