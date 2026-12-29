"""Kokoro (Apache-2.0) VO for an ITT episode: python3 tts.py <ep_dir>  -> vo/<key>.wav + vo/timing.json"""
import sys, os, json, soundfile as sf, numpy as np
from kokoro_onnx import Kokoro
ep = sys.argv[1]; S = json.load(open(os.path.join(ep, 'script.json')))
c = os.path.expanduser('~/.cache/kokoro')
k = Kokoro(os.path.join(c, 'kokoro-v1.0.onnx'), os.path.join(c, 'voices-v1.0.bin'))
out = []; t = 0.0
for key, who, text, gap in S['lines']:
    p = os.path.join(ep, 'vo', key + '.wav')
    v, sp = S['voices'][who]
    if not os.path.exists(p):
        a, sr = k.create(text, voice=v, speed=sp, lang='en-us')
        sf.write(p, a, sr)
    a, sr = sf.read(p)
    nz = np.where(np.abs(a) > 0.01)[0]; s0, s1 = nz[0] / sr, nz[-1] / sr    # trim silence
    out.append(dict(key=key, who=who, text=text, file=p, trim=[s0, s1], start=round(t, 3), dur=round(s1 - s0, 3)))
    t += (s1 - s0) + gap
json.dump(dict(lines=out, total=round(t, 2)), open(os.path.join(ep, 'vo', 'timing.json'), 'w'), indent=1)
for o in out: print(o['key'], o['start'], o['dur'], o['text'][:50])
print('TOTAL', round(t, 2))
