#!/usr/bin/env bash
# The code was written on a box where inputs live at fixed /workspace paths. This script recreates that layout
# with symlinks into this checkout and clones the three public Oroboro repos whose components the tank imports unchanged.
# Usage: bash setup_workspace.sh   (creates /workspace/..., needs write access there; set WS=/some/dir and edit paths if not)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; WS="${WS:-/workspace}"
mkdir -p "$WS/oroboro-method/repos" "$WS/ramsey" "$WS/oroboro-research/state_summary"
for r in Oroboro epilepsy-sim oroboro-relay; do
  [ -d "$WS/oroboro-method/repos/$r" ] || git clone --depth 1 "https://github.com/caitlynrandels-del/$r.git" "$WS/oroboro-method/repos/$r"
done
ln -sfn "$HERE/ecosystem"                    "$WS/ecosystem"
ln -sfn "$HERE/ramsey/oro"                   "$WS/ramsey/oro"
ln -sfn "$HERE/ramsey/data/wiki.txt"         "$WS/ramsey/wiki.txt"
ln -sfn "$HERE/ramsey/data/wolf.txt"         "$WS/ramsey/wolf.txt"
ln -sfn "$HERE/peterson/sandbox_v4"          "$WS/oroboro-research/peterson_sandbox"
ln -sfn "$HERE/peterson/pass_v1_v3"          "$WS/oroboro-research/state_summary/peterson_pass"
ln -sfn "$WS/oroboro-method/repos/Oroboro/research/metastasis-native" "$WS/oroboro-research/metastasis_native"
# Weather study: unpack the packed archives into weather/, then link /workspace/weather-eco at that folder.
if [ -f "$HERE/weather/MANIFEST.json" ]; then
  python3 "$HERE/tools/unpack_weather.py" --repo "$HERE" --dest "$HERE/weather" || true
fi
ln -sfn "$HERE/weather"                      "$WS/weather-eco"
echo "workspace layout ready under $WS"
echo "next: pip install -r requirements.txt && cd $WS/ecosystem && python3 runner.py --case ramsey --seed 20261128"
echo "weather: cd $WS/weather-eco  (see weather/README.md; speculative, no operational or forecast claims)"
