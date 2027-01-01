#!/usr/bin/env bash
# Rebuilds public/r6 (our R6 cast) and public/mat (game surface maps) from the repo sources after a container reset.
# All of it is our own code output (lib/blockrig.py body, lib/gamehair.py hair, itt/softgb/paint.py prints + decals,
# itt/fast/rbxmat.py x assets/cc0 Poly Haven CC0 detail). Needs /home/user/bpyenv (CLAUDE.md "Rebuilding the tools").
#   bash tools/assets.sh kid mom guest rman rwoman rgirl rboy
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; H3D="$HERE/../../horror3d"
BPY=/home/user/bpyenv/bin/python; TEX=/home/user/softgb_private/tex; UVW=/home/user/softgb_private/block_uvw.json
CHARS="${*:-kid mom rman rwoman rgirl rboy}"
mkdir -p "$TEX" "$HERE/public/r6" "$HERE/public/mat"
if [ ! -f "$TEX/kid_body.png" ]; then
  (cd "$H3D/lib" && RIG=block "$BPY" -c "import blockrig; blockrig.dump_uvw('$UVW')")
  (cd "$H3D/itt/softgb" && python3 paint.py "$UVW" "$TEX")
fi
(cd "$H3D" && R6_HAIR=2 "$BPY" itt/fast/export_r6.py -- "$HERE/public/r6" $CHARS)
for c in $CHARS; do cp "$TEX/${c}_body.png" "$TEX"/${c}_face_*.png "$HERE/public/r6/"; done
(cd "$H3D/itt/fast" && "$BPY" export_gamemat.py "$HERE/public/mat")
# v10 (Gneef reference comparison 2027-01-01): replace the decals with the classic-style set and add the
# fabric / woodgrain / plastic surface maps. Hair comes from src/hat/hairmesh.ts at render time (no files).
python3 "$HERE/tools/faces_rbx.py" "$HERE/public/r6" $CHARS
python3 "$HERE/tools/make_rbxmat.py" "$HERE/public/mat"
echo "assets ok: $(du -sh "$HERE/public" | cut -f1)"
