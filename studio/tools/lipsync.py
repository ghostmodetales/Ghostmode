"""Audio-driven lip-sync: every voice wav -> per-frame mouth level 0..3 (30 fps) -> <episode>/lipsync.js (window.LIP).
Levels are relative to the line's own loudness, with a 2-frame minimum hold so mouths don't flicker.
python3 tools/lipsync.py episodes/<id>"""
import sys, os, json, wave
import numpy as np
def main(ep):
    out = {}
    vo = os.path.join(ep, 'audio', 'vo')
    for f in sorted(os.listdir(vo)) if os.path.isdir(vo) else []:
        if not f.endswith('.wav'): continue
        with wave.open(os.path.join(vo, f)) as w:
            sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
            a = np.frombuffer(w.readframes(n), np.int16).astype(float).reshape(-1, ch).mean(1) / 32768
        hop = sr // 30; m = len(a) // hop
        rms = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2)) for i in range(m)])
        if not len(rms): continue
        r = rms / (np.percentile(rms, 95) + 1e-9)
        lv = np.digitize(r, [.10, .35, .70])            # 0 rest, 1 small, 2 open, 3 wide
        for i in range(1, len(lv) - 1):                 # 2-frame minimum hold
            if lv[i] != lv[i - 1] and lv[i] != lv[i + 1]: lv[i] = lv[i - 1]
        out[f[:-4]] = [int(x) for x in lv]
    open(os.path.join(ep, 'lipsync.js'), 'w').write('window.LIP = ' + json.dumps(out, separators=(',', ':')) + ';\n')
    print('lipsync:', ', '.join(f'{k} {len(v)}f' for k, v in out.items()))
if __name__ == '__main__': main(sys.argv[1])
