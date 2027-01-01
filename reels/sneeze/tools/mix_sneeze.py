# 'Don't Sneeze' mix (generators shared with tools/mix_chair.py). Replaces <skill>/scripts/mix.py for this episode. The template's bundled music/whooshes (numbers-bgm, huss) have no
# licence statement (THIRD_PARTY_NOTICES), so NOTHING here is sampled: every sound is synthesised with numpy/scipy
# (our own work, commercially usable). Same structure as mix.py: event table addressed by Wf(line, word), the bed is
# ducked under the voice and drops out before the reveal, output audio/mix_raw.wav (48 kHz, exact video length).
import json, numpy as np, soundfile as sf
from scipy.signal import butter, lfilter, resample_poly
from scipy.ndimage import maximum_filter1d, uniform_filter1d
SR, FPS, TOTAL = 48000, int(__import__('os').environ.get('FPS', 30)), int(__import__('os').environ.get('FRAMES', 1165))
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

def inhale(d=1.6):   # something breathing in: rising band noise
    n = r.standard_normal(int(d * SR)); e = np.linspace(0, 1, len(n)) ** 1.6 * np.minimum(1, np.linspace(8, 0, len(n)))
    return bp(n, 300, 1800) * e * 0.5
def sneeze_burst():  # short noisy burst + low body (the sneeze impact)
    n = r.standard_normal(int(0.35 * SR)); e = np.exp(-np.arange(len(n)) / (0.07 * SR))
    return bp(n, 900, 6000) * e * 0.9 + thump(70, 0.35) * 0.6
def wind(d):
    n = r.standard_normal(int(d * SR)); return lp(n, 420) * 0.35 * (0.6 + 0.4 * np.sin(np.arange(len(n)) / SR * 2 * np.pi * 0.2))
def key_turn():
    return np.concatenate([click(), np.zeros(int(0.06 * SR)), click() * 0.8])
def itch(d=0.6):     # tiny nasal tremble: fast amplitude-modulated hiss
    n = r.standard_normal(int(d * SR)); tt = np.arange(len(n)) / SR
    return bp(n, 2000, 5000) * (0.5 + 0.5 * np.sin(2 * np.pi * 14 * tt)) * 0.25
SNEEZE = Wf(14, 1)
cue('low hit f0 (hook)', 0, thump(42, 0.9), 0.9); cue('under-bed breath f0', 0, inhale(1.2), 0.5, -0.2)
cue('rule: "swap" hit', Wf(0, 9), thump(50, 0.5), 0.7)
cue('yard wind', Wf(2, 0) - 2, wind((Wf(5, 0) - Wf(2, 0)) / FPS), 0.6, 0.2)
cue('Mr. Cole sneezes', Wf(2, 2), sneeze_burst(), 0.7, 0.2); cue('body goes empty', Wf(2, 2) + 6, cluster(1.6), 0.45)
cue('scarecrow pole creak', Wf(3, 8) - 4, creak(0.9, 260), 0.9, 0.3)
cue('padlock chain', Wf(4, 4), clink(), 0.9); cue('padlock click', Wf(4, 5), click(), 0.9)
cue('Mom turns the key', Wf(5, 1), key_turn(), 0.9, 0.4)
cue('torch click', Wf(5, 5), click(), 0.7)
cue('pill bottle rattle', Wf(7, 5), clink(), 0.6); cue('pill bottle rattle 2', Wf(7, 5) + 3, clink(), 0.4)
cue('lamp click off', Wf(8, 0) - 2, click(), 0.9)
cue('clock flips to 3:00', Wf(9, 0) - 2, tick(), 0.9)
cue('nose itch', Wf(9, 4), itch(0.9), 0.8)
cue('bed creak (sits up)', Wf(10, 0), creak(0.6, 380), 0.8)
cue('the thing breathes in', Wf(11, 5) - 3, inhale(1.9), 1.0, -0.2)
heart(Wf(12, 0), 5); cues.append(f"{Wf(12, 0):5d}  heartbeat x5")
cue('nose itch 2', Wf(13, 1), itch(0.8), 0.9)
cue('rise into the sneeze', SNEEZE - 2 - int(1.2 * FPS), swell(1.2), 0.8)
cue('THE SNEEZE (flash)', SNEEZE - 1, sneeze_burst(), 1.1); cue('swap stinger', SNEEZE - 1, cluster(2.6), 1.0); cue('swap hit', SNEEZE - 1, thump(36, 1.0), 1.1)
cue('her breath under the bed', Wf(15, 0), inhale(1.0), 0.5, -0.2)
cue('bed creak (it sits up)', Wf(16, 5), creak(1.0, 330), 0.9)
cue('head snap (last beat)', TOTAL - int(0.45 * FPS), thump(48, 0.4), 0.9); cue('last stinger', TOTAL - int(0.45 * FPS), cluster(1.2), 0.6)
x = np.arange(N) / SR
bed = (np.sin(2 * np.pi * 49 * x) + 0.8 * np.sin(2 * np.pi * 49.6 * x) + 0.35 * np.sin(2 * np.pi * 73.4 * x + np.sin(2 * np.pi * 0.09 * x))) * 0.18
air = lp(r.standard_normal(N), 650) * 0.12 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * x))
box = np.zeros(N)  # sparse music-box motif (our own), before the lamp goes out
for j, (f0, p) in enumerate([(0, 659.3), (18, 622.3), (36, 659.3), (54, 493.9), (90, 587.3), (108, 523.3), (126, 440.0)]):
    for rep in range(int(Wf(2, 0) * 0), Wf(8, 0) - 2, 192):
        s = fr(rep + f0); seg = chime(p, 1.1)[: max(0, min(N, s + fr(30)) - s)] * 0.3; box[s:s + len(seg)] += seg
LATE = Wf(8, 0) / FPS
b2 = bed + air + box * (x < LATE)
b2 = b2 + (x > LATE) * (np.sin(2 * np.pi * 41.2 * x) * 0.16 + np.sin(2 * np.pi * 58.3 * x) * 0.09)
vin = np.abs(v); k = int(0.25 * SR)
act = uniform_filter1d(maximum_filter1d((vin > 0.02).astype(float), k), int(0.1 * SR))
gain = 10 ** ((-6 - 6 * act) / 20)
q0, q1 = fr(SNEEZE - 1 - int(0.45 * FPS)), fr(SNEEZE - 1)   # silence just before the sneeze
ramp = np.ones(N); ramp[q0:q1] = 0; ramp[q0 - fr(6):q0] = np.linspace(1, 0, fr(6))
gain *= ramp * np.minimum(1, x / 0.05)
fade = np.ones(N); fade[-fr(int(FPS)):] = np.linspace(1, 0.4, fr(int(FPS)))
mix = np.stack([v, v], 1) * 1.0 + np.stack([b2, b2 * 0.97], 1) * (gain * fade)[:, None] * 0.5 + sfx * 0.55
sf.write('audio/mix_raw.wav', mix, SR)
open('audio/cues.md', 'w').write("frame  time    event   (all sounds synthesised in tools/mix_sneeze.py, no samples)\n" + "\n".join(cues) + "\n")
print(len(cues), 'cues; mix', round(N / SR, 2), 's')
