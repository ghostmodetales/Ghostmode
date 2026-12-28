#!/usr/bin/env bash
# copy an episode + shared lib into build/<id> (what HyperFrames renders)
set -euo pipefail; cd "$(dirname "$0")/.."; EP="$1"; SRC="episodes/$EP"; B="build/$EP"
python3 tools/timeline.py "$SRC" >/dev/null
rm -rf "$B" && mkdir -p "$B" && cp -r "$SRC/." "$B/" && rm -rf "$B/audio/vo" && cp -r lib vendor fonts "$B/"
