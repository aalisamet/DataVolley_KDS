"""Fixed-seed stress test of production detectors, without training on archive data."""
import json
import os
from pathlib import Path
from random import Random
from statistics import stdev

from server import DEFAULT_DIR, MatchAnalyzer
from pilot_models import pilot_models
from experiment_protocol import START, END, LENGTH, TEST_SEEDS, SCENARIOS, measure, percentile, ratio


def stream(seed, scenario, attack):
    rng = Random(seed)
    for n in range(1, LENGTH+1):
        u = rng.random()
        drop = SCENARIOS[scenario] if START <= n <= END else 0
        if scenario == 'gradual':
            drop *= (n-START+1)/(END-START+1)
        row = dict(sequence=n, setNumber=1, servingTeam=None, setterPositionBefore={},
                   winnerTeam='HOME', touches=[])
        if attack and n%3:
            # Transfer a fraction of the baseline kill probability to errors.
            code = '#' if u < .45*(1-drop) else '=' if u < .55 else '/' if u < .63 else '+'
            row['touches'] = [dict(team='HOME',playerId='02',skill='ATTACK',evaluationCode=code)]
        if not attack and n%2:
            row.update(servingTeam='AWAY',setterPositionBefore={'HOME':4},
                       winnerTeam='HOME' if u < .65*(1-drop) else 'AWAY')
        yield row


def evaluate(rows, engine, control):
    points = []
    for row in rows:
        result = engine.process(row)
        if result['assessments']:
            a, = result['assessments']
            points.append((row['sequence'], bool(result['alerts']), a['conditionMet']))
    return measure(points,START,END,control)


def summary(runs):
    total = lambda key: sum(r[key] for r in runs)
    tp,fp,fn = (total(k) for k in ('tp','fp','fn'))
    results = dict(tp=tp,fp=fp,fn=fn,unavailable=total('unavailable'),opportunities=total('opportunities'),
                   precision=ratio(tp,tp+fp),recall=ratio(tp,tp+fn),f1=ratio(2*tp,2*tp+fp+fn),
                   extraPer100=ratio(100*fp,total('opportunities')))
    for field in ('delay','opportunityDelay','recovery'):
        values = [r[field] for r in runs if r[field] is not None]
        results[field] = dict(n=len(values),median=percentile(values,.5),p90=percentile(values,.9))
    # Resample independent runs, never individual overlapping observations.
    rng = Random(71)
    scores = [r['tp'] for r in runs if r['tp'] or r['fn']]
    boot = [sum(rng.choices(scores,k=len(scores)))/len(scores) for _ in range(500)] if scores else []
    results['recallCI'] = [percentile(boot,q) for q in (.025,.975)]
    rates = [100*r['fp']/r['opportunities'] for r in runs if r['opportunities']]
    results['extraRateSE'] = stdev(rates)/len(rates)**.5 if len(rates)>1 else None
    if not scores:
        results['precision'] = results['f1'] = None
    return results


def run(folder):
    attack,rot,_ = pilot_models(folder,'2019-03-01')
    _,llr,_ = pilot_models(folder,'2019-03-01',True)
    methods = {'rotationFixed':{},'difference':dict(rotation_model=rot),
               'likelihood':dict(rotation_model=llr,likelihood=True),
               'attackFixed':dict(window_rallies=10),'attackLearned':dict(attack_model=attack)}
    records = {}
    for scenario in SCENARIOS:
        records[scenario] = {}
        for name,opts in methods.items():
            runs = [evaluate(stream(seed,scenario,name.startswith('attack')),MatchAnalyzer(**opts),
                             scenario=='control') for seed in TEST_SEEDS]
            records[scenario][name] = summary(runs)
    return records


if __name__ == '__main__':
    print(json.dumps(run(Path(os.environ.get('DVW_DIR',DEFAULT_DIR))), indent=2, allow_nan=False))
