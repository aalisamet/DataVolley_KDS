"""Categorical attack model and a separately calibrated lower-tail alarm."""
import json
from collections import Counter
from pathlib import Path

OUTCOMES = ('#', '=', '/', 'in_play')
VALUES = (1, -1, -1, 0)
PRIOR_WEIGHT = 20


def outcome(code):
    return code if code in OUTCOMES[:3] else 'in_play'


def fit_prior(matches):
    counts = Counter(outcome(a['evaluationCode']) for match in matches for rally in match
                     for a in rally['touches'])
    total = counts.total() + len(OUTCOMES)
    return {key: (counts[key] + 1) / total for key in OUTCOMES}


def expected_efficiency(prior, history):
    """Posterior mean of categorical net efficiency given pre-window history."""
    total = PRIOR_WEIGHT + history.total()
    return sum(value * (PRIOR_WEIGHT * prior[key] + history[key])
               for key, value in zip(OUTCOMES, VALUES)) / total


def load_model(path):
    model = json.loads(Path(path).read_text())
    if model['version'] != 1 or set(model['prior']) != set(OUTCOMES):
        raise ValueError('Unsupported attack calibration artifact')
    return model
