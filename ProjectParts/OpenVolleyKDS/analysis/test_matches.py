"""Run complete synthetic match acceptance tests against a running Java simulator."""
import argparse
from collections import Counter
import time

from analyze import SimulatorClient
from detectors import MatchAnalyzer


def consume(client, scenario):
    match = client.start(scenario, 42, 1)
    engine, events, results = MatchAnalyzer(), [], []
    until = time.monotonic() + 15
    while time.monotonic() < until:
        page = client.page(match['matchId'], engine.cursor, limit=7)
        for event in page['items']:
            results.append(engine.process(event))
            events.append(event)
        assert page['nextAfter'] == engine.cursor
        if not page['items'] and page['status'] == 'FINISHED':
            break
        if not page['items']:
            time.sleep(.01)
    else:
        raise AssertionError('Match did not finish')

    assert client.page(match['matchId'], 0, limit=7)['items'] == events[:7]
    assert engine.process(events[-1]) is None
    previous = None
    set_wins = Counter()
    for rally in events:
        before, after, winner = rally['scoreBefore'], rally['scoreAfter'], rally['winnerTeam']
        assert all(after[side] - value == (side == winner) for side, value in before.items())
        assert rally['rallyNumberInSet'] == sum(after.values())
        if previous and previous['setNumber'] == rally['setNumber']:
            assert previous['winnerTeam'] == rally['servingTeam'] and previous['scoreAfter'] == before
        previous = rally
        target = 15 if rally['setNumber'] == 5 else 25
        if max(after.values()) >= target and abs(after['HOME'] - after['AWAY']) >= 2:
            set_wins[winner] += 1
    assert max(set_wins.values()) == 3
    counts = Counter(a['type'] for result in results for a in result['alerts'])
    print(f'{scenario}: {len(events)} rallies, alerts={dict(counts)}')
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--simulator', default='http://127.0.0.1:8080')
    args = parser.parse_args()
    client = SimulatorClient(args.simulator)
    for scenario, rotation in [('ROTATION_SIDEOUT_SLUMP', 4), ('P2_SIDEOUT_SLUMP', 2)]:
        results = consume(client, scenario)
        key = 'ROTATIONAL_BOTTLENECK'
        assert all(not any(a['type'] == key for a in r['alerts']) for r in results[:5])
        hit, = [a for a in results[5]['alerts'] if a['type'] == key]
        assert hit['evidence']['team'] == 'HOME'
        assert hit['evidence']['rotation'] == rotation and hit['evidence']['cusum'] == 3

    results = consume(client, 'P4_RECOVERY')
    assert [r['assessments'][0]['evidence']['cusum'] for r in results[:6]] == [.5, 1, 1.5, 2, 2.5, 2]
    assert all(not any(a['type'] == 'ROTATIONAL_BOTTLENECK' for a in r['alerts']) for r in results[:6])

    results = consume(client, 'ATTACK_EFFICIENCY_SLUMP')
    assert all(not any(a['type'] == 'EFFICIENCY_COLLAPSE' for a in r['alerts']) for r in results[:4])
    hit, = [a for a in results[4]['alerts'] if a['type'] == 'EFFICIENCY_COLLAPSE']
    assert hit['evidence']['playerId'] == 'MAVI-2'
    assert hit['evidence']['attempts'] == hit['evidence']['blocked'] == 5
    assert hit['evidence']['efficiency'] == -1
    consume(client, 'NORMAL')
    print('All match acceptance checks passed.')


if __name__ == '__main__':
    main()
