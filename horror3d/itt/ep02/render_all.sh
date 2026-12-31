#!/bin/sh
# Full EP02 render, fast EEVEE game-style config (lib/fastlook.py). Resumable: existing frames are skipped.
# Measured 2026-12-31 on this 4-core cloud box: 3.8 s/frame -> ~4.3 h for 4097 frames.
# Do NOT start without the owner's OK on the time (target was <= 60 min; see CLAUDE.md "Fast render config").
cd "$(dirname "$0")"
OUT=${OUT:-out/frames_eevee}
for P in ST KT BR PK; do
  /home/user/bpyenv/bin/python ep02.py -- --place $P --engine eevee --out $OUT >> out/render_eevee_$P.log 2>&1
done
echo ALLDONE >> out/render_eevee_done.txt
