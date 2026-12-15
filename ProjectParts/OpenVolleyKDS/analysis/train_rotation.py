"""Evaluate learned and fixed rotation CUSUM on chronological DVW match splits."""
import argparse
import hashlib
import json
from pathlib import Path
from statistics import mean
from urllib.request import urlopen

from detectors import MatchAnalyzer
from protocol import BUDGET as FLAG_BUDGET, verify_pilot
from dvw_attacks import read_dvw
from rotation_model import fit
from train_attack import BASE, MATCHES



def replay(match, model=None, *, likelihood=False):
    detector = MatchAnalyzer(rotation_model=model, likelihood=likelihood)
    assessments, alarms = {}, set()
    for rally in match:
        result = detector.process(rally)
        for assessment in result['assessments']:
            if assessment['type'] == 'ROTATIONAL_BOTTLENECK':
                assessments[rally['sequence']] = assessment
        if any(a['type'] == 'ROTATIONAL_BOTTLENECK' for a in result['alerts']):
            alarms.add(rally['sequence'])
    return assessments, alarms


def calibrate(model, match, *, likelihood=False):
    scores, _ = replay(match, dict(model, threshold=float('inf')), likelihood=likelihood)
    if len(scores) < 10:
        raise ValueError('At least ten eligible calibration rallies required')
    values = sorted(a['evidence']['cusum'] for a in scores.values())
    # Strict > means ties at the cutoff all remain below the alert boundary.
    cutoff = values[len(values) - int(FLAG_BUDGET * len(values)) - 1]
    return cutoff, len(values), sum(s > cutoff for s in values)


def summary(rows, events):
    flags = [k for k, a in rows.items() if a['conditionMet']]
    brier = mean((a['evidence']['expectedSideoutProbability'] -
                  a['evidence']['sideoutWon']) ** 2 for a in rows.values())
    return dict(flagged_rallies=len(flags), alarms=len(events), alarm_sequences=sorted(events), brier=brier)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True)
    parser.add_argument('--model', type=Path, required=True)
    parser.add_argument('--results', type=Path, required=True)
    parser.add_argument('--download', action='store_true')
    args = parser.parse_args()
    args.data.mkdir(parents=True, exist_ok=True)
    matches, files = [], []
    for date, name in MATCHES:
        path = args.data / name
        if args.download and not path.exists():
            with urlopen(BASE + name, timeout=20) as response:
                path.write_bytes(response.read())
        match = read_dvw(path)
        matches.append(match)
        files.append(dict(date=date, source=BASE+name, rallies=len(match),
                          eligible=len(replay(match)[0]), sha256=hashlib.sha256(path.read_bytes()).hexdigest()))

    folds = []
    for index in verify_pilot(files):
        model = fit(matches[:index-1])
        threshold, cal_count, cal_flags = calibrate(model, matches[index-1])
        model.update(threshold=threshold, training_dates=[f['date'] for f in files[:index-1]],
                     calibration_date=files[index-1]['date'], calibration_flag_budget=FLAG_BUDGET)
        fixed, old_alarms = replay(matches[index])
        learned, new_alarms = replay(matches[index], model)
        if fixed.keys() != learned.keys() or not learned:
            raise ValueError('Test requires common, non-empty eligible observations')
        folds.append(dict(model=model, test_date=files[index]['date'],
                          training_eligible=sum(model['counts'].values()), calibration_eligible=cal_count,
                          calibration_flagged=cal_flags, eligible=len(learned),
                          fixed=summary(fixed, old_alarms), learned=summary(learned, new_alarms),
                          common_alarm_sequences=sorted(old_alarms & new_alarms)))
    args.model.write_text(json.dumps(model, indent=2) + '\n')
    args.results.write_text(json.dumps(dict(files=files, folds=folds), indent=2) + '\n')
    print(json.dumps(folds, indent=2))


if __name__ == '__main__':
    main()
