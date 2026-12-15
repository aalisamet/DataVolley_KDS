"""Learn and load a pooled side-out probability model."""
import json
import math
from collections import Counter
from pathlib import Path

OPPONENT = {'HOME': 'AWAY', 'AWAY': 'HOME'}
ROTATIONS = tuple(range(1, 7))


def sideout(rally):
    receiver = OPPONENT.get(rally['servingTeam'])
    rotation = rally['setterPositionBefore'].get(receiver)
    winner = rally['winnerTeam']
    if receiver is None or rotation not in ROTATIONS or winner not in OPPONENT:
        return None
    return receiver, rotation, int(winner == receiver)


def fit(matches):
    totals, wins = Counter(), Counter()
    for match in matches:
        for rally in match:
            observation = sideout(rally)
            if observation is not None:
                _, rotation, won = observation
                totals[rotation] += 1
                wins[rotation] += won
    if not totals:
        raise ValueError('No valid side-out training observations')
    overall = (wins.total() + 1) / (totals.total() + 2)
    weight = 20
    probabilities = {str(r): (wins[r] + weight * overall) / (totals[r] + weight)
                     for r in ROTATIONS}
    return dict(version=1, probabilities=probabilities, overall_probability=overall,
                counts={str(r): totals[r] for r in ROTATIONS},
                wins={str(r): wins[r] for r in ROTATIONS}, tolerance=.15)


def load_rotation_model(path):
    model = json.loads(Path(path).read_text())
    rates = model.get('probabilities', {})
    if (model.get('version') != 1 or set(rates) != {str(r) for r in ROTATIONS}
            or not all(0 < p < 1 for p in rates.values())
            or not 0 <= model['tolerance'] < 1
            or not math.isfinite(model['threshold']) or model['threshold'] < 0):
        raise ValueError('Invalid rotation model')
    return model
