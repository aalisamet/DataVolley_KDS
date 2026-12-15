"""OV-06 paired rotation ablation on pinned matches."""
import argparse
import json
from pathlib import Path

from dvw_attacks import read_dvw
from inventory import inventory
from protocol import BUDGET, verify_pilot
from rotation_model import fit
from train_rotation import calibrate, replay, summary


def compare(training, calibration, test):
    pooled = fit(training)
    variants = {'demo': None,
                'fixed': dict.fromkeys(pooled['probabilities'], .65),
                'global': dict.fromkeys(pooled['probabilities'], pooled['overall_probability']),
                'rotation': pooled['probabilities'], 'likelihood': pooled['probabilities']}
    common = None
    results = {}
    for name, rates in variants.items():
        llr = name == 'likelihood'
        model = None
        if rates is None:
            h = 2.5
            reference, _ = replay(calibration)
            n = len(reference)
            flags = sum(a['conditionMet'] for a in reference.values())
        else:
            model = dict(pooled, probabilities=rates)
            h, n, flags = calibrate(model, calibration, likelihood=llr)
            if flags > BUDGET * n:
                raise ValueError('Calibration budget exceeded')
            model['threshold'] = h
        rows, events = replay(test, model, likelihood=llr)
        if not rows or (common is not None and rows.keys() != common):
            raise ValueError('Different eligible test rallies')
        common = rows.keys()
        cases = [dict(sequence=i, setNumber=test[i-1]['setNumber'], **rows[i]['evidence'])
                 for i in sorted(events)]
        results[name] = dict(threshold=h, calibration_eligible=n, calibration_flags=flags,
                             eligible=len(rows), **summary(rows, events), cases=cases)
    return results


def experiment(folder):
    files = inventory(folder)
    indices = verify_pilot(files)
    matches = [read_dvw(folder / f['source'].split('/')[-1]) for f in files]
    return {files[i]['date']: compare(matches[:i-1], matches[i-1], matches[i]) for i in indices}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    print(json.dumps(experiment(parser.parse_args().folder), indent=2))
