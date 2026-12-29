#!/usr/bin/env bash
# Build one episode end to end, in the cloud (GitHub Actions or a Claude cloud session).
#   bash tools/build.sh <episode-id> [--skip-render]
# Output: out/<episode-id>.mp4 (1080x1920, 30 fps, H.264 high, ~12 Mb/s, AAC 48 kHz, -14.5 LUFS)
set -euo pipefail
cd "$(dirname "$0")/.."
EP="${1:?episode id}"; SRC="episodes/$EP"; B="build/$EP"; OUT="out"
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1
mkdir -p "$OUT" "$B"
python3 tools/tts.py "$SRC"                      # makes only missing voice lines (free Kokoro model from GitHub Releases)
python3 tools/timeline.py "$SRC"
python3 tools/lipsync.py "$SRC"
python3 tools/audio.py "$SRC"
rm -rf "$B" && mkdir -p "$B" && cp -r "$SRC/." "$B/" && rm -rf "$B/audio/vo" && cp -r lib vendor fonts "$B/"
sed -i -E "s/data-duration=\"[0-9.]+\"/data-duration=\"$(python3 -c "import json;print(json.load(open('$SRC/timeline.json'))['DUR'])")\"/" "$B/index.html"
DUR=$(python3 -c "import json;print(json.load(open('$SRC/timeline.json'))['DUR'])")
if [[ "${2:-}" != "--skip-render" ]]; then
  SS="portrait"   # native 1080x1920: Chrome rasterises the vectors at the final size (no scaling anywhere)
  npx hyperframes render "$B" -o "$B/picture.mp4" --fps 30 --quality delivery --crf 12 --resolution "$SS" --workers auto --quiet
fi
GRADE=$(python3 -c "import json;print(json.load(open('$SRC/episode.json')).get('grade',''))")
python3 tools/finish.py "$B/picture.mp4" "$SRC/audio/mix.wav" "$DUR" "$OUT/$EP.mp4" "$GRADE"
node tools/qa.mjs "$EP" --sheet "$OUT/$EP.mp4"
