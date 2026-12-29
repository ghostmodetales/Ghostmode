#!/bin/bash
# demo post: picture.mp4 (375 f, 1080x1920) + the EP01 master mix and captions for 62.95-75.45 s -> out.mp4
# usage: post.sh picture.mp4 ep01_mix.wav ep01_captions.ass out.mp4
set -e
P=$1; MIX=$2; ASS=$3; OUT=$4
FONTS=$(cd "$(dirname "$0")/../../../studio/fonts" && pwd)
D0=62.95; DUR=12.5
ffmpeg -v error -y -i "$P" -ss $D0 -t $DUR -i "$MIX" -filter_complex \
 "[0:v]setpts=PTS+$D0/TB,subtitles=$ASS:fontsdir=$FONTS,setpts=PTS-STARTPTS,noise=alls=2:allf=t,format=yuv420p[v];[1:a]afade=t=in:d=0.15,afade=t=out:st=$(echo "$DUR-0.5"|bc):d=0.5[a]" \
 -map "[v]" -map "[a]" -c:v libx264 -profile:v high -preset slow -crf 16 -maxrate 24M -bufsize 48M -r 30 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest "$OUT"
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,nb_frames -of csv=p=0 "$OUT"
