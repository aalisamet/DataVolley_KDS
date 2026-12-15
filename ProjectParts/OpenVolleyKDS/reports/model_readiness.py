"""Offline check of the v2.02 snapshot. Does not grant rights or read DVW files."""
import json
from pathlib import Path

def load(name):
    return json.loads(Path(__file__).with_name(name).read_text(encoding='utf8'))

def summarize():
    pilot = load('inventory.json')
    candidates = load('v2-candidates.json')
    accepted = [r for r in candidates if 'counts' in r['audit']]
    sizes = {}
    for r in pilot:
        sizes.setdefault(r['competition'], set()).add(r['sha256'])
    return dict(pilot=len(pilot), largestCompetition=max(map(len, sizes.values()), default=0),
                candidates=len(candidates), structural=len(accepted),
                rotationWarnings=sum(bool(r['audit']['counts']['rotationWarnings']) for r in accepted),
                usSeasonMismatch=sum(r['group']=='US' and r['audit']['date'][:4]
                                     not in r['audit']['season'] for r in accepted))

if __name__ == '__main__':
    result = summarize()
    print(json.dumps(result, indent=2))
    if result != dict(pilot=5, largestCompetition=1, candidates=199, structural=189,
                      rotationWarnings=7, usSeasonMismatch=177):
        raise SystemExit('Inventory changed. Review the v2.14 decision.')
