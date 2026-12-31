#!/bin/sh
# full EP02 render, here, resumable (render_range skips frames that exist). One place per process, all 4 cores each.
cd "$(dirname "$0")"
for P in ST KT BR PK; do
  /home/user/bpyenv/bin/python ep02.py -- --place $P --out out/frames >> out/render_$P.log 2>&1
done
echo ALLDONE >> out/render_done.txt
