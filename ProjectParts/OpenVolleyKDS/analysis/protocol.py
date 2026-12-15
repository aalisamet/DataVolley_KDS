"""OV-04 chronological pilot v1. Both trainers use the same immutable file list."""
import json
from pathlib import Path

PILOT = Path(__file__).resolve().parents[1] / 'reports' / 'inventory.json'
BUDGET = .10
WINDOW = 10
TEST_DATES = ('2019-03-01', '2020-08-11')


def test_indices(files):
    dates = [f['date'] for f in files]
    if len(dates) != 5 or dates != sorted(set(dates)) or tuple(dates[-2:]) != TEST_DATES:
        raise ValueError('Expected five chronological matches with the two pinned test dates')
    if len({f['sha256'] for f in files}) != len(files):
        raise ValueError('Duplicate match across partitions')
    return tuple(dates.index(date) for date in TEST_DATES)


def verify_pilot(files):
    expected = json.loads(PILOT.read_text())
    keys = ('date', 'source', 'sha256', 'rallies')
    if [[f[k] for k in keys] for f in files] != [[f[k] for k in keys] for f in expected]:
        raise ValueError('Pilot differs from the OV-01 manifest')
    return test_indices(files)
