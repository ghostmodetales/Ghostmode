# Fallback for <skill>/scripts/words.py when the faster-whisper model (huggingface.co) cannot be downloaded.
# Writes the same story/voice/words.json ([{w,line,s,e}]). Line spans are exact (each line synthesised alone by
# tools/tts_onnx.py); inside a line, word boundaries are placed by phoneme count (Kokoro's own G2P) and then snapped
# to the quietest 10 ms frame within +-90 ms, so pauses at commas/full stops land between words.
import json, re, numpy as np, soundfile as sf
from kokoro_onnx.tokenizer import Tokenizer
tok = Tokenizer()
y, sr = sf.read('story/voice/voice.wav'); y = y if y.ndim == 1 else y[:, 0]
hop = sr // 100; env = np.sqrt(np.convolve(y ** 2, np.ones(hop) / hop, 'same'))
lines = [l.strip() for l in open('story/script.txt') if l.strip()]
spans = json.load(open('story/voice/lines.json'))
out = []
for li, l in enumerate(lines):
    ws = l.split(); s0, e0 = spans[li]['s'], spans[li]['e']
    wt = []
    for w in ws:
        ph = tok.phonemize(re.sub(r'[^A-Za-z0-9\' ]', '', w) or w, 'en-us')
        wt.append(max(2, len(ph.replace(' ', ''))) + (3 if re.search(r'[.,?!]["”]?$', w) else 0))
    cum = np.cumsum([0] + wt) / sum(wt)
    b = [s0 + (e0 - s0) * c for c in cum]
    for j in range(1, len(b) - 1):  # snap inner boundaries to local energy minimum
        c = int(b[j] * sr); r = int(0.09 * sr)
        lo, hi = max(int(s0 * sr), c - r), min(int(e0 * sr), c + r)
        if hi > lo: b[j] = (lo + int(np.argmin(env[lo:hi]))) / sr
    for j, w in enumerate(ws):
        out.append({'w': w, 'line': li, 's': round(b[j], 3), 'e': round(max(b[j] + 0.05, b[j + 1] - 0.02), 3)})
json.dump(out, open('story/voice/words.json', 'w'), indent=0)
for li in range(len(lines)):
    ws = [o for o in out if o['line'] == li]
    print(f"{li:2d} {ws[0]['s']:6.2f}-{ws[-1]['e']:6.2f} {lines[li]}")
