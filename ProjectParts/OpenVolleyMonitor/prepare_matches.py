"""Install only the five pinned examples in a local, untracked folder."""
import argparse
import hashlib
from pathlib import Path
from urllib.request import urlopen

from server import DEFAULT_DIR
from replay import FILES, verified_file


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-dir', type=Path)
    args = parser.parse_args()
    DEFAULT_DIR.mkdir(parents=True, exist_ok=True)
    for key, entry in FILES.items():
        path = DEFAULT_DIR / entry['source'].split('/')[-1]
        if not path.exists():
            if args.from_dir:
                data = verified_file(args.from_dir, key).read_bytes()
            else:
                with urlopen(entry['source'], timeout=30) as response:
                    data = response.read(5_000_001)
            if hashlib.sha256(data).hexdigest() != entry['sha256']:
                raise ValueError(f'{key}: içerik özeti uyuşmuyor.')
            with path.open('xb') as output:
                output.write(data)
        verified_file(DEFAULT_DIR, key)
        print(key, 'OK')


if __name__ == '__main__':
    main()
