"""Run both pilots twice, compare all four outputs to the frozen reference."""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    folder = parser.parse_args().folder
    root = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory() as work:
        for name in ('attack', 'rotation'):
            for run in range(2):
                model = Path(work) / f'{name}-{run}.json'
                report = Path(work) / f'{name}-{run}-results.json'
                subprocess.run([sys.executable, root / f'train_{name}.py', '--data', folder,
                                '--model', model, '--results', report], check=True, stdout=subprocess.DEVNULL)
                for actual, reference in [(model, root / f'{name}_model_v1.json'),
                                          (report, root.parent / 'reports' / f'{name}_model_results.json')]:
                    if actual.read_bytes() != reference.read_bytes():
                        raise ValueError(f'{reference.name} differs on run {run+1}')
            print(name, 'two identical runs matching frozen model and results')


if __name__ == '__main__':
    main()
