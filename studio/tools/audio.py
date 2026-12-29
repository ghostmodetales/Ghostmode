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
    if k == 'vacuum':
        return (.7 * noise(n, 500, 3500, seed) + .5 * np.sin(2 * np.pi * 118 * t) + .3 * np.sin(2 * np.pi * 236 * t)) * np.minimum(1, np.minimum(u * 10, (1 - u) * 10)) * (1 + .15 * np.sin(2 * np.pi * 7 * t))
    if k == 'sneeze':
        n = S(.5); u = np.linspace(0, 1, n); return noise(n, 600, 6000, seed) * np.exp(-u * 5) + .4 * np.sin(2 * np.pi * np.cumsum(500 - 300 * u) / SR) * np.exp(-u * 8)
    if k == 'boing':
        n = S(.55); t = np.arange(n) / SR; f = 220 + 160 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 4) + 120 * np.exp(-t * 6)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * ex(n, .22)
    if k == 'step':
        n = S(.09); return noise(n, 120, 1800, seed) * ex(n, .015) + .6 * np.sin(2 * np.pi * 90 * np.arange(n) / SR) * ex(n, .02)
    if k == 'ding':
        n = S(1.0); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 1568 * t) + .5 * np.sin(2 * np.pi * 2350 * t) + .25 * np.sin(2 * np.pi * 3136 * t)) * ex(n, .3)
    if k == 'squeak':
        n = S(.22); t = np.arange(n) / SR; f = 1400 + 900 * np.sin(np.pi * t / .22); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * np.linspace(0, 1, n))
    if k in ('slide_up', 'slide_down'):
        n = S(c.get('len', .5)); u = np.linspace(0, 1, n); f = (300 + 900 * u) if k == 'slide_up' else (1200 - 900 * u)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + .3 * np.sin(2 * np.pi * 6 * u * c.get('len', .5))) * np.sin(np.pi * u) ** .5
    if k == 'zip':
        n = S(.18); u = np.linspace(0, 1, n); f = 600 + 3000 * u; return .6 * np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 - u) + .4 * noise(n, 2000, 8000, seed) * (1 - u)
    if k == 'tick':
        n = S(.04); return noise(n, 2000, 9000, seed) * ex(n, .004)
    if k == 'crunch':
        n = S(.3); y = noise(n, 800, 7000, seed) * ex(n, .08); return y * (np.random.default_rng(seed).random(n) > .55)
    if k == 'knock':
        n = S(.5); y = np.zeros(n)
        for j, o in enumerate((0, .16)):
            m = S(.12); z = (np.sin(2 * np.pi * 180 * np.arange(m) / SR) + noise(m, 200, 2500, seed + j)) * ex(m, .025); y[S(o):S(o) + m] += z
        return y
    if k == 'hum':
        return (np.sin(2 * np.pi * 60 * t) + .5 * np.sin(2 * np.pi * 120 * t) + .2 * noise(n, 100, 600, seed)) * np.minimum(1, np.minimum(u * 8, (1 - u) * 8))
    if k == 'bubble':
        n = S(.12); t = np.arange(n) / SR; f = 500 + 1600 * t / .12; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / .12)
    if k == 'thump':
        n = S(.3); t = np.arange(n) / SR; f = 110 * np.exp(-t * 14) + 45; return np.sin(2 * np.pi * np.cumsum(f) / SR) * ex(n, .07)
    raise SystemExit('unknown sfx kind ' + k)

def music(n, style, seed):
    """Original procedural underscore (no samples, no melodies from anywhere): comedy = bouncy pizzicato in C major,
    mystery = creeping pizzicato in A minor with a soft vibraphone. 30 s loop-safe pattern."""
    t = np.arange(n) / SR; y = np.zeros(n)
    bpm = 118 if style == 'comedy' else 92; beat = 60 / bpm
    def pluck(f, at, L=.28, g=1.0, bright=1.0):
        m = S(L); i0 = S(at)
        if i0 >= n: return
        tt = np.arange(min(m, n - i0)) / SR
        z = (np.sin(2 * np.pi * f * tt) + .35 * bright * np.sin(4 * np.pi * f * tt) + .12 * bright * np.sin(6 * np.pi * f * tt)) * np.exp(-tt / (L / 4))
        y[i0:i0 + len(z)] += g * z
    if style == 'comedy':
        bass = [65.4, 98.0, 82.4, 98.0, 87.3, 110.0, 98.0, 123.5]          # C G E G F A G B (walking, original)
        mel = [523.3, 0, 659.3, 587.3, 0, 523.3, 659.3, 784.0, 0, 698.5, 659.3, 0, 587.3, 0, 523.3, 0]
        k = 0; at = 0.0
        while at < n / SR:
            pluck(bass[k % 8], at, .32, .9, .6)
            if mel[k % 16]: pluck(mel[k % 16], at + beat / 2, .18, .32, 1.2)
            if k % 2 == 1: pluck(2200, at, .03, .08, 0)                      # soft tick
            at += beat; k += 1
    else:
        bass = [110.0, 0, 130.8, 0, 123.5, 0, 116.5, 0]                     # A . C . B . Bb . (creep, original)
        vib = [440.0, 523.3, 493.9, 0, 415.3, 0, 392.0, 0]
        k = 0; at = 0.0
        while at < n / SR:
            if bass[k % 8]: pluck(bass[k % 8], at, .4, .9, .5)
            if k % 4 == 2 and vib[(k // 4) % 8]: pluck(vib[(k // 4) % 8], at, 1.2, .25, .2)
            at += beat / 2 * 2; k += 1
    return y / (np.abs(y).max() + 1e-9)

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
    if b.get('music'): bed += music(n, b['music'], 7) * b.get('music_gain', .12)
    k, i = 0.0, 0
    while k < T['END'] and b['passby_gain'] > 0:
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
    print('mix.wav', round(n / SR, 2), 's; stingers', len(qa), '; max bed before stingers', max([q['bed_peak'] for q in qa] or [0]))

if __name__ == '__main__': main(sys.argv[1])
