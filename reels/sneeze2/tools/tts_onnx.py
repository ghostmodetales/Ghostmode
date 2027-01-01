# Drop-in for <skill>/scripts/tts.py (same args: voice speed out). The template's tts.py needs the PyTorch `kokoro`
# package, which downloads hexgrad/Kokoro-82M from huggingface.co (not reachable from this cloud box). This uses the
# same Kokoro v1.0 weights through kokoro-onnx (Apache-2.0, cached in ~/.cache/kokoro). Each line is synthesised on
# its own, edge-trimmed, then joined with the template's breath gaps; line spans go to story/voice/lines.json.
import sys, os, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
voice = sys.argv[1]; speed = float(sys.argv[2]); out = sys.argv[3]
LONG = [int(x) for x in os.environ.get('LONG_GAPS', '13,15').split(',') if x]
lines = [l.strip() for l in open('story/script.txt') if l.strip()]
c = os.path.expanduser('~/.cache/kokoro')
k = Kokoro(f'{c}/kokoro-v1.0.onnx', f'{c}/voices-v1.0.bin')
sr = 24000; chunks = [np.zeros(int(sr * 0.05), np.float32)]; spans = []; t = 0.05
def trim(a, thr=0.012):
    idx = np.where(np.abs(a) > thr)[0]
    return a[max(0, idx[0] - 240): idx[-1] + 480] if len(idx) else a
for i, l in enumerate(lines):
    a, _ = k.create(l, voice=voice, speed=speed, lang='en-us')
    a = trim(np.asarray(a, np.float32))
    spans.append({'line': i, 's': round(t, 3), 'e': round(t + len(a) / sr, 3)})
    chunks.append(a); t += len(a) / sr
    gap = 0.4 if i in LONG else 0.12
    chunks.append(np.zeros(int(sr * gap), np.float32)); t += gap
y = np.concatenate(chunks); y = y / max(1e-6, np.abs(y).max()) * 0.89
sf.write(out, y, sr)
json.dump(spans, open('story/voice/lines.json', 'w'), indent=0)
print(out, round(len(y) / sr, 2), 's', len(' '.join(lines).split()), 'words ->', round(len(' '.join(lines).split()) / (len(y) / sr) * 60), 'wpm')
