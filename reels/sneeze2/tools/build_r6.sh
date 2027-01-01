#!/usr/bin/env bash
# Production chain for this reel = <skill>/scripts/build.sh, same 7 steps and the template's own scripts, adapted to
# this 4-core cloud box (documented deviations, see CLAUDE.md "roblox-reels horror"):
#  1 voice: tools/tts_onnx.py (same Kokoro v1.0 voice via kokoro-onnx; PyTorch `kokoro` needs huggingface.co, blocked)
#  2 word times: tools/words_kokoro.py (faster-whisper model is on huggingface.co, blocked) -> same words.json format
#  3 sound: ${MIX} (all synthesised; the bundled mp3s have no licence) + the template's loudnorm
#  4 frames: template render command, SCALE=1 (1080x1920 native), CONCURRENCY=4 (= cores), local headless shell
#  5+6 captions: template captions.py BEFORE the encode, overlaid in ONE x264 pass (template encodes twice)
#  7 QA: template short_qa.py
set -euo pipefail
SKILL="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../skill" && pwd)"
PY="${PYTHON:-python3}"; VOICE="${1:-af_heart}"; SPEED="${2:-1.2}"
GRADE="${GRADE:-eq=gamma=1.32:saturation=1.3:contrast=1.05,colorbalance=rs=-0.07:gs=-0.02:bs=0.13:rm=-0.05:gm=0:bm=0.11:rh=-0.02:bh=0.05,unsharp=5:5:0.4:5:5:0}"   # v10 Roblox-night grade: calibrated 2027-01-01 to the Gneef reference frames (median value 0.17-0.6 vs ref 0.38-0.72; blue lifted)
TAIL="${TAIL:-70}"; SCALE="${SCALE:-0.6666667}"; CONC="${CONCURRENCY:-4}"; COMP="${COMP:-HatTown}"; FPS="${FPS:-30}"; MIX="${MIX:-tools/mix_sneeze2.py}"
BROWSER="${BROWSER_EXECUTABLE:-/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell}"
FONT=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
W=$(python3 -c "print(round(1080*$SCALE))"); H=$(python3 -c "print(round(1920*$SCALE))")
mkdir -p story/voice audio out/captions out/final out/qa
T0=$(date +%s.%N); ph(){ echo "PHASE $1 $(python3 -c "import time;print(round(time.time()-$T0,1))") s"; }
echo "1/7 voice";   "$PY" tools/tts_onnx.py "$VOICE" "$SPEED" story/voice/voice.wav; ph voice
echo "2/7 word times"; "$PY" tools/words_kokoro.py > out/qa/words.txt; cp story/voice/words.json src/hat/words.json
FRAMES=$(python3 -c "import json;w=json.load(open('story/voice/words.json'));print(round(w[-1]['e']*$FPS)+$TAIL)"); echo "FRAMES=$FRAMES @ $FPS fps"; ph words
echo "3/7 sound";   FPS=$FPS FRAMES=$FRAMES "$PY" "$MIX"
ffmpeg -y -v error -i audio/mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 audio/mix.wav; ph sound
echo "4/7 captions"
"$PY" "$SKILL/scripts/captions.py" story/voice/words.json out/captions --w "$W" --h "$H" --fps "$FPS" --frames "$FRAMES" --max-width 0.64 --font "$FONT" ${KEYS:+--keys "$KEYS"} > out/qa/captions.txt; ph captions
echo "5/7 frames (software GL: swangle)"
rm -rf out/frames
REMOTION_FPS=$FPS npx remotion render src/index.ts "$COMP" out/frames --sequence --image-format=jpeg --jpeg-quality=95 --scale "$SCALE" --gl=swangle --concurrency "$CONC" --timeout 240000 --browser-executable="$BROWSER" --log=error; ph frames
echo "6/7 encode (frames + caption overlay + mix, one pass)"
ffmpeg -y -v error -framerate "$FPS" -pattern_type glob -i 'out/frames/element-*.jpeg' -i out/captions/captions_alpha.mov -i audio/mix.wav -filter_complex "[0:v]${GRADE}[g];[g][1:v]overlay=format=auto,format=yuv420p[v]" -map "[v]" -map 2:a:0 -c:v libx264 -crf 16 -preset slow -profile:v high -c:a aac -b:a 256k -shortest -movflags +faststart out/final/captioned.mp4; ph encode
echo "7/7 QA"; "$PY" "$SKILL/scripts/short_qa.py" out/final/captioned.mp4 out/qa | head -8; ph qa
echo "done: out/final/captioned.mp4"
