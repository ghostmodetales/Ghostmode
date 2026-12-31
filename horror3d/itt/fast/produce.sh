#!/usr/bin/env bash
# 10-minute production run (owner brief 2026-12-31). Hard timeout 600 s for the whole video.
# Needs the cached place exports from bake_place.py (one-time per episode build, NOT inside the 10 min).
set -euo pipefail
EP=${EP:-ep02}; PLACES=${PLACES:-ST,KT,BR,PK}; W=${W:-720}; H=${H:-1280}; WORKERS=${WORKERS:-4}
HERE=$(cd "$(dirname "$0")" && pwd); EPD=$HERE/../$EP
FR=${FR:-$EPD/out/frames_fast}; OUT=${OUT:-$EPD/out/fast}
mkdir -p "$FR" "$OUT"
T0=$(date +%s); ph() { echo "PHASE $1 $(( $(date +%s) - T0 )) s"; }
run() {
  set -euo pipefail; cd "$EPD"
  # 1. story + narration (cached Kokoro VO; tts.py only makes missing lines)
  test -s "$EPD/vo/timing.json"; ph narration
  # 2. scene prep: cached exports must exist
  for P in ${PLACES//,/ }; do test -s /home/user/softgb_private/fast/$EP/$P/scene.glb; done; ph prep
  # 3. render (4 browsers, SwiftShader)
  node "$HERE/run.cjs" --places "$PLACES" --out "$FR" --workers "$WORKERS" --w "$W" --h "$H" --preset "$HERE/presets.json" | grep -E "^(JOBS|RENDERED|PAGEERR|MISSING)"
  ph render
  # 4. audio mix, captions, encode, ffprobe
  rm -f "$OUT/mix.wav" "$OUT/captions.ass"
  python3 "$EPD/post.py" "$FR" "$OUT" --fast | tail -3
  ph post
}
export -f run ph; export T0 EP PLACES W H WORKERS HERE EPD FR OUT
timeout 600 bash -c run || { echo "FAILED or exceeded 600 s"; exit 1; }
echo "TOTAL $(( $(date +%s) - T0 )) s"
