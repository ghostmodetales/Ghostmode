"""timeline.json + audio/vo/*.wav -> audio/mix.wav (+ audio/qa.json). Deterministic: numpy only, no paid APIs.
Every SFX is synthesised from a fixed seed. A cue may set "file": "audio/sfx/x.wav" to use a recorded/free sound instead.
python3 tools/audio.py episodes/<id>"""
import sys, os, json, wave
import numpy as np
SR = 48000
def S(s): return int(round(s * SR))
def noise(n, lo, hi, seed):
    x = np.random.default_rng(seed).standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0; y = np.fft.irfft(X, n); return y / (np.abs(y).max() + 1e-9)
def ex(n, tau): return np.exp(-np.arange(n) / SR / tau)
def read_wav(p):
    with wave.open(p) as w:
        sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes(); b = w.readframes(n)
    a = np.frombuffer(b, dtype={2: np.int16, 4: np.int32}[sw]).astype(np.float64) / (2 ** (8 * sw - 1))
    a = a.reshape(-1, ch).mean(axis=1)
    if sr != SR: a = np.interp(np.linspace(0, len(a) - 1, int(len(a) * SR / sr)), np.arange(len(a)), a)
    return a
def write_wav(p, a):
    a = np.clip(a, -1, 1); st = np.stack([a, a], 1)
    with wave.open(p, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())

def synth(c, seed):
    k = c['kind']; L = c.get('len', .5); n = S(L); t = np.arange(n) / SR; u = np.linspace(0, 1, n)
    if k == 'boom':
        f = c.get('freq', 120) * np.exp(-t * 2.2) + 28
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * ex(n, L / 3.2) + .25 * noise(n, 20, 300, seed) * ex(n, .12)
    if k == 'thud':
        n = S(.25); t = np.arange(n) / SR; return np.sin(2 * np.pi * 70 * t) * ex(n, .05) + .5 * noise(n, 100, 1500, seed) * ex(n, .02)
    if k == 'clunk':
        n = S(.2); return noise(n, 300, 4000, seed) * ex(n, .012) + .7 * np.sin(2 * np.pi * 160 * np.arange(n) / SR) * ex(n, .05)
    if k == 'ping':
        n = S(.35); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 1320 * t) + .4 * np.sin(2 * np.pi * 1980 * t)) * ex(n, .08)
    if k == 'pop':
        n = S(.2); t = np.arange(n) / SR; f = 900 * np.exp(-t * 18) + 200; return np.sin(2 * np.pi * np.cumsum(f) / SR) * ex(n, .05)
    if k == 'hit':
        n = S(.6); t = np.arange(n) / SR; return np.sin(2 * np.pi * 55 * t) * ex(n, .18) + .5 * noise(n, 1500, 9000, seed) * ex(n, .03)
    if k in ('swoosh', 'whip'):
        n = S(c.get('len', .35)); u = np.linspace(0, 1, n); return noise(n, 500, 7000, seed) * np.sin(np.pi * u) ** 2
    if k == 'riser':
        f = 200 + 900 * u ** 2; return (.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * noise(n, 800, 5000, seed)) * u ** 1.5
    if k == 'splash':
        n = S(.9); return noise(n, 300, 6000, seed) * ex(n, .25) * (1 - np.exp(-np.arange(n) / SR / .01))
    if k == 'reverse':
        y = noise(n, 200, 6000, seed) * ex(n, L / 4); return y[::-1]
    if k == 'glitch':
        y = np.sign(np.sin(2 * np.pi * (80 + 400 * (np.floor(u * 9) % 3)) * t)) * .6 + .4 * noise(n, 2000, 9000, seed)
        return y * (np.floor(u * 14) % 2)
    if k == 'lull':
        return (np.sin(2 * np.pi * 220 * t) + .5 * np.sin(2 * np.pi * 277 * t) + .3 * np.sin(2 * np.pi * 330 * t)) * np.sin(np.pi * u)
    if k == 'creak':
        f = 90 + 60 * np.sin(2 * np.pi * 3 * t); saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
        return saw * np.sin(np.pi * u) * (.6 + .4 * noise(n, 200, 2000, seed))
    raise SystemExit('unknown sfx kind ' + k)

def gain_windows(n, wins, depth, fade):
    g = np.ones(n); f = max(1, S(fade))
    for a, b in wins:
        i, j = max(0, S(a)), min(n, S(b))
        if j <= i: continue
        g[i:j] = np.minimum(g[i:j], depth); r = np.linspace(1, depth, f)
        i0 = max(0, i - f); g[i0:i] = np.minimum(g[i0:i], r[f - (i - i0):])
        j1 = min(n, j + f); g[j:j1] = np.minimum(g[j:j1], r[::-1][:j1 - j])
    return g

def place(buf, y, at, g):
    i = S(at); j = min(len(buf), i + len(y))
    if j > i: buf[i:j] += y[:j - i] * g

def main(ep_dir):
    T = json.load(open(os.path.join(ep_dir, 'timeline.json'))); n = S(T['DUR'])
    vo = np.zeros(n); bed = np.zeros(n); fx = np.zeros(n)
    for v in T['vo']: place(vo, read_wav(os.path.join(ep_dir, 'audio', 'vo', v['key'] + '.wav')), T['TL'][v['key']], 1.0)
    b = T['bed']; t = np.arange(n) / SR
    bed += noise(n, 30, 180, 1) * (.8 + .2 * np.sin(2 * np.pi * .7 * t)) * b['rumble_gain'] + noise(n, 400, 2500, 2) * b['hiss_gain']
    bed += (np.sin(2 * np.pi * 55 * t) + .5 * np.sin(2 * np.pi * 82.4 * t + 1)) * (.6 + .4 * np.sin(2 * np.pi * .13 * t)) * b['drone_gain']
    k, i = 0.0, 0
    while k < T['END']:
        m = S(.9); place(bed, noise(m, 300, 3000, 10 + i) * np.exp(-((np.arange(m) / SR - .45) / .18) ** 2), k, b['passby_gain']); k += b['passby_every_s']; i += 1
    stingers = []
    for j, c in enumerate(T['sfx']):
        y = read_wav(os.path.join(ep_dir, c['file'])) if c.get('file') else synth(c, 100 + j)
        place(fx, y / (np.abs(y).max() + 1e-9), c['t'], c['gain'])
        if c.get('stinger'): stingers.append(c['t'])
    bed *= gain_windows(n, [(s - .2, s) for s in stingers], 0.0, .02)          # silence before every stinger
    bed *= gain_windows(n, [(s, s + .6) for s in stingers], 10 ** (-8 / 20), .15)  # duck through the hit
    bed *= gain_windows(n, [(T['TL'][v['key']], T['TL'][v['key']] + T['VO_DUR'][v['key']]) for v in T['vo']], 10 ** (-4 / 20), .08)
    bed *= gain_windows(n, [(T['END'], T['DUR'] + 1)], 0.0, .12)               # clean outro
    mix = vo + bed + fx; mix *= .89 / (np.abs(mix).max() + 1e-9)
    write_wav(os.path.join(ep_dir, 'audio', 'mix.wav'), mix)
    qa = [dict(t=round(s, 3), bed_peak=float(np.abs(bed[S(s - .18):S(s)]).max())) for s in stingers]
    json.dump(dict(stingers=qa, dur=T['DUR']), open(os.path.join(ep_dir, 'audio', 'qa.json'), 'w'), indent=1)
    print('mix.wav', round(n / SR, 2), 's; stingers', len(qa), '; max bed before stingers', max(q['bed_peak'] for q in qa))

if __name__ == '__main__': main(sys.argv[1])
