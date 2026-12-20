#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export DVW_DIR="${DVW_DIR:-$HOME/.local/share/openvolley/dvw}"
scratch=$(mktemp -d)
pid=""
cleanup() {
  if [[ -n "$pid" ]]; then kill "$pid" 2>/dev/null || true; wait "$pid" || true; fi
  rm -f "$scratch"/{java.log,comparison.json,reception.json,context.json,controlled.json}
  rmdir "$scratch"
}
trap cleanup EXIT
mvn package -q
python3 -m unittest discover -s analysis
python3 analysis/repeat_pilot.py "$DVW_DIR"
python3 analysis/compare_rotation.py "$DVW_DIR" > "$scratch/comparison.json"
cmp "$scratch/comparison.json" reports/rotation_comparison.json
python3 analysis/reception.py "$DVW_DIR" > "$scratch/reception.json"
cmp "$scratch/reception.json" reports/reception.json
java -jar target/openvolley-kds-0.1.0.jar --server.address=127.0.0.1 --server.port=0 >"$scratch/java.log" 2>&1 &
pid=$!
for _ in {1..90}; do
  if grep -q 'Tomcat started on port' "$scratch/java.log"; then break; fi
  kill -0 "$pid" || { cat "$scratch/java.log"; exit 1; }
  sleep .5
done
port=$(sed -nE 's/.*Tomcat started on port ([0-9]+).*/\1/p' "$scratch/java.log" | tail -1)
[[ -n "$port" ]] || { cat "$scratch/java.log"; exit 1; }
export OV_SIMULATOR="http://127.0.0.1:$port"
python3 analysis/test_matches.py --simulator "$OV_SIMULATOR"
cd ../OpenVolleyMonitor
python3 controlled_study.py > "$scratch/controlled.json"
cmp "$scratch/controlled.json" ../OpenVolleyKDS/reports/controlled.json
python3 -m unittest discover
python3 validate_context.py > "$scratch/context.json"
cmp "$scratch/context.json" ../OpenVolleyKDS/reports/v2-validation.json
python3 ../OpenVolleyKDS/reports/model_readiness.py
python3 browser_check.py
