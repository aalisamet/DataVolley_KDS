"""Read the Java simulator over REST. Run with: python3 analysis/analyze.py MATCH_ID."""
import argparse
import json
import time
from urllib.parse import quote
from urllib.request import Request, urlopen
from detectors import MatchAnalyzer
from attack_model import load_model
from dvw_attacks import read_dvw
from rotation_model import load_rotation_model


class SimulatorClient:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip('/')

    def request(self, path, payload=None):
        data = None if payload is None else json.dumps(payload).encode()
        req = Request(self.base_url + path, data=data, headers={'Content-Type': 'application/json'})
        with urlopen(req, timeout=5) as result:
            return json.load(result)

    def start(self, scenario, seed, interval_ms, home='MAVI', away='KIRMIZI'):
        return self.request('/v1/simulations', dict(
            homeTeamId=home, awayTeamId=away, scenario=scenario, seed=seed, intervalMs=interval_ms, rulesetId='INDOOR_DEMO_V1'))

    def page(self, match_id, after, limit=50):
        return self.request(f'/v1/matches/{quote(match_id, safe="")}/rallies?after={after}&limit={limit}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('match_id', nargs='?')
    parser.add_argument('--dvw', help='Replay a complete indoor DataVolley match locally')
    parser.add_argument('--simulator', default='http://127.0.0.1:8080')
    parser.add_argument('--attack-model', help='JSON artifact from train_attack.py')
    parser.add_argument('--rotation-model', help='JSON artifact from train_rotation.py')
    args = parser.parse_args()
    if bool(args.match_id) == bool(args.dvw):
        parser.error('Provide either MATCH_ID or --dvw FILE')
    engine = MatchAnalyzer(
        load_model(args.attack_model) if args.attack_model else None,
        rotation_model=load_rotation_model(args.rotation_model) if args.rotation_model else None)
    if args.dvw:
        for rally in read_dvw(args.dvw):
            print(json.dumps(engine.process(rally), ensure_ascii=False))
        return
    client = SimulatorClient(args.simulator)
    while True:
        page = client.page(args.match_id, engine.cursor)
        for rally in page['items']:
            print(json.dumps(engine.process(rally), ensure_ascii=False), flush=True)
        if not page['items']:
            if page['status'] == 'FINISHED':
                return
            time.sleep(.2)


if __name__ == '__main__':
    main()
