# Replaces <skill>/scripts/mix.py for this episode. The template's bundled music/whooshes (numbers-bgm, huss) have no
# licence statement (THIRD_PARTY_NOTICES), so NOTHING here is sampled: every sound is synthesised with numpy/scipy
# (our own work, commercially usable). Same structure as mix.py: event table addressed by Wf(line, word), the bed is
# ducked under the voice and drops out before the reveal, output audio/mix_raw.wav (48 kHz, exact video length).
import json, numpy as np, soundfile as sf
from scipy.signal import butter, lfilter, resample_poly
from scipy.ndimage import maximum_filter1d, uniform_filter1d
SR, FPS, TOTAL = 48000, 30, int(__import__('os').environ.get('FRAMES', 1290))
N = int(TOTAL / FPS * SR)
words = json.load(open('story/voice/words.json'))
lines = {}
for w in words: lines.setdefault(w['line'], []).append(w)
Wf = lambda l, i: round(lines[l][i]['s'] * FPS)
fr = lambda f: int(f / FPS * SR)
vy, vsr = sf.read('story/voice/voice.wav'); vy = vy if vy.ndim == 1 else vy[:, 0]
voice = resample_poly(vy, SR, vsr)
v = np.zeros(N); v[:min(N, len(voice))] = voice[:N]
r = np.random.default_rng(7)
t = lambda d: np.arange(int(d * SR)) / SR
bp = lambda x, lo, hi: lfilter(*butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'), x)
lp = lambda x, hi: lfilter(*butter(2, hi / (SR / 2)), x)
def env(n, a=0.004, d=0.12):
    x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / d)
def scrape(d=0.7):   # wooden chair leg dragged over planks: band noise with stick-slip judder
    x = t(d); n = r.standard_normal(len(x)); j = 0.55 + 0.45 * (np.sin(2 * np.pi * 23 * x + 3 * np.sin(2 * np.pi * 3 * x)) > 0.2)
    return bp(n, 300, 2400) * j * np.minimum(1, x / 0.03) * np.minimum(1, (d - x) / 0.1) * 0.6
def creak(d=0.6, p=420):
    x = t(d); f = p * (1 + 0.25 * np.sin(2 * np.pi * 1.7 * x)) + 60 * np.sin(2 * np.pi * 31 * x)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR); s = np.sign(s) * np.abs(s) ** 0.6
    return bp(s, 250, 3000) * np.sin(np.pi * x / d) ** 1.5 * 0.35
def tick():
    x = t(0.05); return bp(r.standard_normal(len(x)), 2000, 7000) * env(len(x), 0.0005, 0.008)
def chime(p=523.25, d=2.2):
    x = t(d); return sum(a * np.sin(2 * np.pi * p * m * x) * np.exp(-x * k) for a, m, k in [(1, 1, 1.6), (0.5, 2.76, 3), (0.25, 5.4, 5)]) * 0.35
def clink():
    x = t(0.4); return (np.sin(2 * np.pi * 2900 * x) + 0.6 * np.sin(2 * np.pi * 4170 * x)) * env(len(x), 0.001, 0.06) * 0.35
def click():
    x = t(0.03); return r.standard_normal(len(x)) * env(len(x), 0.0003, 0.004) * 0.9
def ignite():  # match/flame whoomp
    x = t(0.5); return lp(r.standard_normal(len(x)), 1800) * np.minimum(1, x / 0.04) * np.exp(-x * 7) * 0.9
def thump(p=55, d=0.7):
    x = t(d); f = p * (1 + 2 * np.exp(-x * 30)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(x), 0.002, 0.2) * 1.2
def heart(f0, n):
    x = t(0.18); b = thump(48, 0.18)[:len(x)] * 0.8
    for i in range(n): put(b, f0 + i * 21, 0.9); put(b * 0.6, f0 + i * 21 + 6, 0.9)
def swell(d=1.6):  # reverse-cymbal style rise (noise, filtered, exponential)
    x = t(d); return bp(r.standard_normal(len(x)), 1500, 9000) * (x / d) ** 3 * 0.8
def cluster(d=2.5):  # dissonant stinger: minor-second stack, slow decay
    x = t(d); return sum(np.sin(2 * np.pi * p * x + 0.3 * np.sin(2 * np.pi * 5.1 * x)) for p in (110, 116.5, 155.6, 164.8, 233)) * np.exp(-x * 1.2) * np.minimum(1, x / 0.01) * 0.22
def whisper_air(d=1.2):
    x = t(d); return bp(r.standard_normal(len(x)), 3000, 8000) * np.sin(np.pi * x / d) ** 2 * 0.25
sfx = np.zeros((N, 2))
def put(sig, f, g=1.0, pan=0.0):
    s = max(0, fr(f))
    if sig.ndim == 1: sig = np.stack([sig * (1 - max(0, pan)), sig * (1 + min(0, pan))], 1)
    e = min(N, s + len(sig)); sfx[s:e] += sig[:e - s] * g
cues = []
def cue(name, f, sig, g=1.0, pan=0.0):
    put(sig, f, g, pan); cues.append(f"{f:5d}  {f/FPS:6.2f}s  {name}")
cue('chair creeps (frame 0 hit)', 0, scrape(1.2), 0.7, 0.3); cue('low hit f0', 0, thump(45), 0.8)
cue('chair jolts on "empty"', Wf(0, 8), scrape(0.35), 1.0, 0.3)
for i in range(6): cue('clock tick', Wf(2, 0) - 12 + i * 6, tick(), 0.5)
cue('clock chime "seven"', Wf(2, 1), chime(), 0.9)
cue('chair drags out by itself', Wf(2, 6) - 2, scrape(0.8), 1.1, 0.3)
cue('Millers chair creak', Wf(3, 4) - 3, creak(0.7), 1.0); cue('Millers scrape', Wf(3, 4) - 3, scrape(0.5), 0.7)
cue('Parks plate rattles clean', Wf(3, 11), clink(), 0.9); cue('Parks plate rattle 2', Wf(3, 11) + 4, clink(), 0.6)
cue('Mom sets plate', Wf(4, 6), clink(), 0.7)
cue('power cut click', Wf(5, 5) - 7, click(), 0.9); cue('power cut click', Wf(5, 5) - 4, click(), 0.8); cue('power out thud', Wf(5, 5), thump(40, 0.9), 0.9)
cue('chair creak as Mom sits', Wf(6, 9) - 2, creak(0.5, 360), 1.0)
for i in range(3): cue(f'candle ignites {i}', Wf(7, 1) + i * 4, ignite(), 0.6, -0.2 + 0.2 * i)
heart(Wf(8, 0), 9)
cue('Dad chair shoved back', Wf(9, 0) - 2, scrape(0.4), 1.0, -0.3); cue('impact "Get up"', Wf(9, 2), thump(50), 0.9)
cue('chair strains', Wf(10, 2), creak(1.4, 300), 0.8)
cue('whisper air', Wf(13, 0), whisper_air(2.0), 0.6)
cue('rise into reveal', Wf(15, 0) - 2 - 48, swell(1.6), 0.9)
cue('reveal stinger', Wf(15, 0) - 2, cluster(3.0), 1.0); cue('reveal hit', Wf(15, 0) - 2, thump(38, 1.0), 1.1)
cue('morning: single plate', Wf(17, 3), clink(), 0.6)
cue('last chair slides (final beat)', TOTAL - 16, scrape(0.5), 1.0, -0.3); cue('last low hit', TOTAL - 14, thump(36, 0.6), 0.8)
# original drone bed (no samples): detuned low sines + filtered air, slow swell; darker after the power cut
x = np.arange(N) / SR
bed = (np.sin(2 * np.pi * 55 * x) + 0.8 * np.sin(2 * np.pi * 55.7 * x) + 0.35 * np.sin(2 * np.pi * 82.4 * x + np.sin(2 * np.pi * 0.11 * x))) * 0.18
air = lp(r.standard_normal(N), 700) * 0.12 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * x))
box = np.zeros(N)  # sparse music-box motif (A minor), evening only, our own melody
for j, (f0, p) in enumerate([(0, 880), (22, 659.3), (44, 784), (66, 587.3), (110, 880), (132, 659.3), (154, 523.3), (176, 493.9)]):
    for rep in range(0, Wf(5, 5), 240):
        s = fr(rep + f0); seg = chime(p, 1.2)[: max(0, min(N, s + fr(36)) - s)] * 0.35; box[s:s + len(seg)] += seg
b2 = bed + air + box * (x < Wf(5, 5) / FPS)
late = x > Wf(5, 5) / FPS
b2 = b2 + late * (np.sin(2 * np.pi * 41.2 * x) * 0.16 + np.sin(2 * np.pi * 58.3 * x) * 0.09)
vin = np.abs(v); k = int(0.25 * SR)
act = uniform_filter1d(maximum_filter1d((vin > 0.02).astype(float), k), int(0.1 * SR))
gain = 10 ** ((-6 - 6 * act) / 20)
q0, q1 = fr(Wf(15, 0) - 2 - 14), fr(Wf(15, 0) - 2)   # silence just before the reveal
ramp = np.ones(N); ramp[q0:q1] = 0; ramp[q0 - fr(8):q0] = np.linspace(1, 0, fr(8))
gain *= ramp * np.minimum(1, x / 0.05)
fade = np.ones(N); fade[-fr(30):] = np.linspace(1, 0.4, fr(30))
mix = np.stack([v, v], 1) * 1.0 + np.stack([b2, b2 * 0.97], 1) * (gain * fade)[:, None] * 0.5 + sfx * 0.55
sf.write('audio/mix_raw.wav', mix, SR)
open('audio/cues.md', 'w').write("frame  time    event   (all sounds synthesised in tools/mix_chair.py, no samples)\n" + "\n".join(cues) + "\n")
print(len(cues), 'cues; mix', round(N / SR, 2), 's')
