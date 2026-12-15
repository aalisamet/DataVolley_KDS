"""Train and compare an attack alarm with chronological DVW match splits."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
from statistics import mean
from urllib.request import urlopen

from attack_model import OUTCOMES, VALUES, fit_prior, outcome
from detectors import MatchAnalyzer
from protocol import BUDGET as ALERT_BUDGET, WINDOW as WINDOW_RALLIES, verify_pilot
from dvw_attacks import read_dvw

BASE = 'https://raw.githubusercontent.com/openvolley/ovdata/4b9cb9794d5520f24bb828763233e9bd3c8614cb/inst/extdata/scout/'
MATCHES = (
    ('2012-12-28', 'PM06.dvw'),
    ('2015-01-25', 'mlafin_braslovce_nkbm.dvw'),
    ('2018-04-21', '%26stuttgart-schwerin-2018.dvw'),
    ('2019-03-01', '%26190301_kats_beds.dvw'),
    ('2020-08-11', '%26DCup-7.dvw'),
)


def replay(match, model=None, *, window_rallies=None):
    analyzer = MatchAnalyzer(model, window_rallies=window_rallies)
    scores = {}
    alarms = set()
    for rally in match:
        result = analyzer.process(rally)
        for assessment in result['assessments']:
            if assessment['type'] == 'EFFICIENCY_COLLAPSE':
                e = assessment['evidence']
                scores[rally['sequence'], e['team'], e['playerId']] = e
        for alarm in result['alerts']:
            if alarm['type'] == 'EFFICIENCY_COLLAPSE':
                e = alarm['evidence']
                alarms.add((rally['sequence'], e['team'], e['playerId']))
    return scores, alarms


def calibrate(train, calibration):
    model = dict(version=1, prior=fit_prior(train), residual_threshold=float('-inf'), window_rallies=WINDOW_RALLIES)
    scores, _ = replay(calibration, model)
    residuals = sorted(s['residual'] for s in scores.values())
    # Largest observed cutoff within the alert budget, respecting ties.
    cap = int(ALERT_BUDGET * len(residuals))
    if cap < 1:
        raise ValueError('Need at least ten eligible calibration windows')
    candidates = [x for i, x in enumerate(residuals[:cap])
                  if i + 1 == len(residuals) or x < residuals[i + 1]]
    if not candidates:
        raise ValueError('No empirical cutoff within the calibration budget')
    model['residual_threshold'] = candidates[-1]
    return model, len(residuals), sum(r <= candidates[-1] for r in residuals)


def next_five(match, alerts):
    followup = defaultdict(list)
    set_by_seq = {}
    for rally in match:
        seq, set_no = rally['sequence'], rally['setNumber']
        set_by_seq[seq] = set_no
        for touch in rally['touches']:
            key = (set_no, touch['team'], touch['playerId'])
            followup[key].append((seq, VALUES[OUTCOMES.index(outcome(touch['evaluationCode']))]))
    means = []
    for seq, team, player in sorted(alerts):
        future = [value for r, value in followup[set_by_seq[seq], team, player] if r > seq][:5]
        if len(future) == 5:
            means.append(mean(future))
    return dict(observed=len(means), mean=mean(means) if means else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--model', type=Path, required=True)
    parser.add_argument('--results', type=Path, required=True)
    parser.add_argument('--download', action='store_true')
    args = parser.parse_args()
    args.data.mkdir(parents=True, exist_ok=True)
    matches = []
    files = []
    for date, name in MATCHES:
        path = args.data / name
        if args.download and not path.exists():
            with urlopen(BASE + name, timeout=20) as response:
                path.write_bytes(response.read())
        match = read_dvw(path)
        files.append(dict(date=date, source=BASE+name, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                          rallies=len(match), attacks=sum(len(r['touches']) for r in match)))
        matches.append(match)

    folds = []
    for index in verify_pilot(files):
        model, calibration_windows, flagged = calibrate(matches[:index-1], matches[index-1])
        original_scores, original_alarms = replay(matches[index])
        fixed_scores, fixed_alarms = replay(matches[index], window_rallies=WINDOW_RALLIES)
        learned_scores, learned_alarms = replay(matches[index], model)
        if not fixed_scores or fixed_scores.keys() != learned_scores.keys():
            raise ValueError("Expected identical, non-empty attack windows")
        fixed_flags = {k for k,e in fixed_scores.items() if e['efficiency'] <= -.4}
        learned_flags = {k for k,e in learned_scores.items() if e['residual'] <= model['residual_threshold']}
        folds.append(dict(
            training_dates=[f['date'] for f in files[:index-1]], calibration_date=files[index-1]['date'],
            test_date=files[index]['date'], calibration_windows=calibration_windows, calibration_flagged=flagged,
            original_five_rally_windows=len(original_scores), original_five_rally_alarms=len(original_alarms),
            test_windows=len(fixed_scores), residual_threshold=model['residual_threshold'],
            fixed_flags=len(fixed_flags), learned_flags=len(learned_flags),
            common_flags=len(fixed_flags & learned_flags),
            fixed_alarms=len(fixed_alarms), learned_alarms=len(learned_alarms),
            common_alarms=len(fixed_alarms & learned_alarms),
            fixed_followup=next_five(matches[index], fixed_alarms),
            learned_followup=next_five(matches[index], learned_alarms)))
    model.update(training_matches=folds[-1]['training_dates'], calibration_match=folds[-1]['calibration_date'],
                 calibration_alert_budget=ALERT_BUDGET)
    args.model.write_text(json.dumps(model, indent=2) + '\n')
    args.results.write_text(json.dumps(dict(files=files, folds=folds), indent=2)+'\n')
    print(json.dumps(folds, indent=2))


if __name__ == '__main__':
    main()
