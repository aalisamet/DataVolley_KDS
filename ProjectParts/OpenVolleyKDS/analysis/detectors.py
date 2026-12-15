"""Deterministic demo detectors for the OpenVolleyKDS v1 rally stream."""
import math
from collections import Counter, defaultdict, deque

from attack_model import expected_efficiency, outcome
from rotation_model import sideout

ATTACK_CODES = frozenset('#=/+-!')


def likelihood_step(p0, won):
    """OV-05 tests a prespecified 25% relative drop in side-out probability."""
    if not 0 < p0 < 1 or won not in (0, 1):
        raise ValueError('Expected a probability in (0, 1) and a binary outcome')
    p1 = .75 * p0
    if not 0 < p1 < p0:
        raise ValueError('Alternative probability outside numerical range')
    return math.log(.75) if won else math.log1p(-p1) - math.log1p(-p0)


class MatchAnalyzer:
    def __init__(self, attack_model=None, *, window_rallies=None, rotation_model=None, likelihood=False):
        if likelihood and rotation_model is None:
            raise ValueError('Likelihood CUSUM requires separate calibration')
        self.likelihood = likelihood
        self.rotation_model = rotation_model
        self.attack_model = attack_model
        self.attack_history = defaultdict(Counter)
        self.cursor = 0
        self.set_number = None
        self.cusum = defaultdict(int)
        self.window = deque(maxlen=window_rallies or (attack_model or {}).get('window_rallies', 5))
        self.active = set()

    def process(self, rally):
        seq = rally['sequence']
        if seq <= self.cursor:
            return None
        if seq != self.cursor + 1:
            raise ValueError(f'Expected rally {self.cursor + 1}, received {seq}')
        set_number = rally['setNumber']
        observation = sideout(rally)
        attacks = Counter(
            (touch['team'], touch['playerId'], touch['evaluationCode'])
            for touch in rally['touches']
            if touch['skill'] == 'ATTACK'
            and touch['playerId']
            and touch['evaluationCode'] in ATTACK_CODES
        )
        if set_number != self.set_number:
            self.cusum.clear()
            if self.attack_model is not None:
                for prior_rally in self.window:
                    self._record_attack_history(prior_rally)
            self.window.clear()
            self.active.clear()
            self.set_number = set_number

        alerts, assessments = [], []
        if observation is not None:
            receiving, rotation, won = observation
            subject = (receiving, rotation)
            previous = self.cusum[subject]
            if self.rotation_model is None:
                # Exact integer arithmetic for the demo threshold.
                current = max(0, previous + 65 - 100 * won - 15)
                score, prior_score = current / 100, previous / 100
                probability, threshold, tolerance = .65, 2.5, .15
            else:
                model = self.rotation_model
                probability, threshold, tolerance = (
                    model['probabilities'][str(rotation)], model['threshold'], model['tolerance'])
                if self.likelihood:
                    step = likelihood_step(probability, won)
                    current = max(0, previous + step)
                else:
                    current = max(0, previous + probability - won - tolerance)
                score, prior_score = current, previous
            self.cusum[subject] = current
            evidence = dict(team=receiving, rotation=rotation, sideoutWon=bool(won),
                            cusum=score, previousCusum=prior_score, threshold=threshold,
                            expectedSideoutProbability=probability)
            if self.likelihood:
                evidence.update(method='bernoulli-llr', alternativeProbability=.75 * probability,
                                logLikelihoodIncrement=step)
            else:
                evidence['tolerance'] = tolerance
            self._assess(alerts, assessments, 'ROTATIONAL_BOTTLENECK', subject, score > threshold,
                         evidence)

        if self.attack_model is not None and len(self.window) == self.window.maxlen:
            self._record_attack_history(self.window[0])
        self.window.append(attacks)
        totals = Counter()
        for item in self.window:
            totals.update(item)
        players = sorted({(team, player) for team, player, _ in totals})
        for team, player in players:
            count = sum(totals[team, player, code] for code in ATTACK_CODES)
            if len(self.window) < self.window.maxlen or count < 5:
                continue
            kills, errors, blocked = (totals[team, player, code] for code in '#=/')
            net = kills - errors - blocked
            efficiency = net / count
            evidence = dict(team=team, playerId=player, attempts=count, kills=kills,
                            errors=errors, blocked=blocked, efficiency=efficiency,
                            threshold=-0.4, firstSequence=seq - self.window.maxlen + 1)
            condition = 5 * net <= -2 * count
            if self.attack_model is not None:
                history = self.attack_history[team, player]
                expected = expected_efficiency(self.attack_model['prior'], history)
                residual = efficiency - expected
                threshold = self.attack_model['residual_threshold']
                condition = residual <= threshold
                evidence.update(expectedEfficiency=expected, residual=residual,
                                threshold=threshold, thresholdMetric='efficiencyResidual',
                                referenceAttacks=history.total(), fixedThresholdMet=5 * net <= -2 * count)
            self._assess(alerts, assessments, 'EFFICIENCY_COLLAPSE', (team, player), condition, evidence)
        self.cursor = seq
        return dict(sequence=seq, assessments=assessments, alerts=alerts, anomalous=bool(
            any(assessment['conditionMet'] for assessment in assessments)))

    def _record_attack_history(self, attacks):
        for (team, player, code), count in attacks.items():
            self.attack_history[team, player][outcome(code)] += count

    def _assess(self, alerts, assessments, kind, subject, is_anomaly, evidence):
        key = (kind, *subject)
        assessment = dict(type=kind, conditionMet=is_anomaly, evidence=evidence)
        assessments.append(assessment)
        if is_anomaly:
            if key not in self.active:
                alerts.append(assessment)
            self.active.add(key)
        else:
            self.active.discard(key)
