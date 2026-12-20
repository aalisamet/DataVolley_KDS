"""Frozen controlled experiment design. No real archive observations or labels."""
from math import ceil

DEV_SEEDS = range(100)
TEST_SEEDS = range(1000,1100)
SCENARIOS = {'control':0, 'mild':.10, 'moderate':.25, 'severe':.40, 'gradual':.25}
START, END, LENGTH = 41, 80, 120


def ratio(n, d):
    return n/d if d else None


def percentile(values, q):
    return sorted(values)[ceil(len(values)*q)-1] if values else None


def measure(points, start, end, control=False):
    """One subject and set. Each point is (rally, new alarm, condition met)."""
    if not all(a[0]<b[0] for a,b in zip(points,points[1:])):
        raise ValueError('Unordered observations')
    eligible = [i for i,(n,_,_) in enumerate(points) if start<=n<=end]
    alarms = [i for i,(_,new,_) in enumerate(points) if new]
    hit = next((i for i in alarms if i in eligible),None) if not control else None
    scored = bool(eligible) and not control
    recovery = None
    if hit is not None:
        recovery = next((n-end for n,_,active in points if n>end and not active),None)
        if not points[eligible[-1]][2]:
            recovery = 0
    return dict(tp=int(hit is not None),fp=len(alarms)-int(hit is not None),
                fn=int(scored and hit is None), unavailable=int(not control and not eligible),
                opportunities=len(points), delay=None if hit is None else points[hit][0]-start,
                opportunityDelay=None if hit is None else hit-eligible[0], recovery=recovery)
