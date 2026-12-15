"""Import pinned research files from a local copy of the two audited repositories."""
import argparse
from pathlib import Path
from server import DEFAULT_DIR
from archive import install, history

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-dir', required=True, type=Path)
    parser.add_argument('--dvw-dir', default=DEFAULT_DIR, type=Path)
    args = parser.parse_args()
    total = install(args.from_dir, args.dvw_dir)
    verified = len(list(history(args.dvw_dir)))
    print(f'{verified}/{total} arşiv maçı hazır.')
    if total != verified:
        raise SystemExit('Arşiv doğrulaması başarısız.')
