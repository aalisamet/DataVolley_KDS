"""OV-09. Conditional side-out pilot at the onset of the post-reception touch."""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

from check_mapping import mapped_points
from inventory import inventory
from protocol import BUDGET, verify_pilot
from rotation_model import fit, sideout


def context(contacts, receiver):
    # Only the occurrence of a third contact is observed, never its type or outcome.
    if len(contacts) < 3:
        return None
    serve, reception = contacts[:2]
    if (serve['skill'] != 'SERVE' or serve['team'] == receiver or
            serve['evaluationCode'] in ('#', '=') or reception['skill'] != 'RECEPTION'
            or reception['team'] != receiver):
        return None
    code = reception['evaluationCode']
    return code if code in ('#', '+', '!', '-', '/') else None


def observations(match):
    for r in match:
        obs = sideout(r)
        if obs:
            team, rotation, won = obs
            yield r, team, rotation, context(r['touches'], team), won


def estimate(training):
    rates = fit(training)['probabilities']
    counts, wins = Counter(), Counter()
    for match in training:
        for _, _, rotation, code, won in observations(match):
            if code:
                counts[rotation, code] += 1
                wins[rotation, code] += won
    return rates, {k: (wins[k] + 20 * rates[str(k[0])]) / (n + 20) for k, n in counts.items()}


def scores(match, rates, adjustments):
    state = defaultdict(float)
    for r, team, rot, code, won in observations(match):
        if not code:
            continue
        key = r['setNumber'], team, rot
        p = adjustments.get((rot, code), rates[str(rot)])
        state[key] = max(0, state[key] + p - won - .15)
        yield key, state[key], (p - won) ** 2


def evaluate(cal, test, rates, adjustments):
    values = sorted(s for _, s, _ in scores(cal, rates, adjustments))
    if len(values) < 10:
        raise ValueError('Insufficient calibration data')
    h = values[len(values)-1-int(BUDGET*len(values))]
    active, errors, alarms, flags = set(), [], 0, 0
    for key, score, error in scores(test, rates, adjustments):
        errors.append(error)
        if score > h:
            flags += 1
            alarms += key not in active
            active.add(key)
        else:
            active.discard(key)
    return dict(n=len(errors), threshold=h, brier=mean(errors), alarms=alarms, flags=flags)


def compare(folder):
    files = inventory(folder)
    matches = [list(mapped_points(folder / f['source'].split('/')[-1])) for f in files]
    for i in verify_pilot(files):
        rates, extra = estimate(matches[:i-1])
        cal, test = matches[i-1:i+1]
        obs = list(observations(test))
        fallback = sum(not c for _, _, _, c, _ in obs)
        unseen = sum(bool(c) and (r, c) not in extra for _, _, r, c, _ in obs)
        # When no qualifying reception exists, retain the rotation-only prediction.
        all_errors = [(extra.get((rot, c), rates[str(rot)]) - won)**2 for _, _, rot, c, won in obs]
        yield dict(date=files[i]['date'], fallback=fallback, unseen=unseen,
                   overallBrierWithFallback=mean(all_errors),
                   rotation=evaluate(cal, test, rates, {}),
                   reception=evaluate(cal, test, rates, extra))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    print(json.dumps(list(compare(parser.parse_args().folder)), indent=2))
