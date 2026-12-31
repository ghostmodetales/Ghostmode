"""EP02 "The Count" full-episode post: VO + original procedural sound (numpy, no samples) + word-timed captions + encode.
   python3 post.py <frames_dir> <out_dir>
Word timing: Kokoro gives no timestamps and the Whisper model host is blocked here, so words are timed from the
audio itself: each line's speech is split at its real pauses (energy gaps >= 70 ms), phrases are matched to the
punctuation, and words inside a phrase are spread by letter weight. Estimated, not recognised (see vo/words.json)."""
import os, sys, json, re, subprocess
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
FR, OUT = sys.argv[1], sys.argv[2]
FAST = '--fast' in sys.argv            # 10-minute mode: cached mix/captions, fast x264 preset, size from the frames
os.makedirs(OUT, exist_ok=True)
FONTDIR = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'studio', 'fonts'))
TL = json.load(open(os.path.join(HERE, 'vo', 'timing.json')))['lines']
END = (round((TL[-1]['start'] + TL[-1]['dur'] + 0.3) * 30)) / 30.0
SR = 48000
N = int(END * SR)
rng = np.random.default_rng(2002)


_cached = FAST and all(os.path.exists(os.path.join(OUT, f)) and os.path.getmtime(os.path.join(OUT, f)) > os.path.getmtime(__file__)
                        for f in ('mix.wav', 'captions.ass'))
if _cached:
    print('cached mix.wav + captions.ass')
else:
    exec(compile('''# ---------------------------------------------------------------- word timing from real pauses
def speech_segments(a, sr, gap=0.07, thr=0.006):
    e = np.convolve(np.abs(a), np.ones(int(sr * 0.01)) / int(sr * 0.01), 'same')
    on = e > thr
    segs, s, quiet = [], None, 0
    for i, v in enumerate(on):
        if v:
            if s is None:
                s = i
            quiet = 0
        elif s is not None:
            quiet += 1
            if quiet > gap * sr:
                segs.append([s / sr, (i - quiet) / sr]); s = None
    if s is not None:
        segs.append([s / sr, len(a) / sr])
    return segs


def align(line):
    a, sr = sf.read(line['file'])
    if a.ndim > 1:
        a = a.mean(1)
    segs = speech_segments(a, sr)
    words = line['text'].split()
    phrases, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r'[,.!?;:]["”]?$', w):
            phrases.append(cur); cur = []
    if cur:
        phrases.append(cur)
    while len(segs) > len(phrases):                 # merge the shortest gap
        g = int(np.argmin([segs[i + 1][0] - segs[i][1] for i in range(len(segs) - 1)]))
        segs[g:g + 2] = [[segs[g][0], segs[g + 1][1]]]
    if len(segs) < len(phrases):                    # fewer pauses than punctuation: one span, spread by weight
        segs, phrases = [[segs[0][0], segs[-1][1]]], [words]
    out = []
    for (s0, s1), ph in zip(segs, phrases):
        w8 = [len(re.sub(r'[^A-Za-z0-9]', '', w)) + 1.2 for w in ph]
        tot, acc = sum(w8), 0.0
        for w, k in zip(ph, w8):
            out.append(dict(w=w, s=round(line['start'] + s0 - line['trim'][0] + (s1 - s0) * acc / tot, 3), line=line['key']))
            acc += k
    return out


WORDS = [w for l in TL for w in align(l)]
json.dump(WORDS, open(os.path.join(OUT, 'words.json'), 'w'), indent=0)


# ---------------------------------------------------------------- sound
def at(t):
    return int(t * SR)


def add(buf, sig, t, gain=1.0):
    i = at(t)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig)); buf[i:j] += sig[:j - i] * gain


def smooth(x, n):
    n = max(1, int(n)); c = np.cumsum(np.concatenate([np.zeros(1), x])); y = (c[n:] - c[:-n]) / n
    return np.concatenate([y, np.full(len(x) - len(y), y[-1])])


def env(n, a=0.005, r=0.2):
    e = np.ones(n); na, nr = int(a * SR), int(r * SR)
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def tone(f, d):
    t = np.arange(int(d * SR)) / SR
    return np.sin(2 * np.pi * f * t)


def boom(d=2.0, f0=85, f1=30):
    t = np.arange(int(d * SR)) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 3)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2)


T = {l['key']: l for l in TL}


def tl(k, frac=0.0):
    return T[k]['start'] + frac * T[k]['dur']


def cut(k, frac=0.0):
    return tl(k, frac) - (0.08 if frac == 0 else 0.0)


def noise(d):
    return rng.standard_normal(int(d * SR))


def bandnoise(d, lo, hi):
    x = noise(d)
    return smooth(x, SR / hi) - smooth(x, SR / lo)


vo = np.zeros(N); amb = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N)
for l in TL:
    a, sr = sf.read(l['file'])
    if a.ndim > 1:
        a = a.mean(1)
    a = a[int(l['trim'][0] * sr):int(l['trim'][1] * sr) + int(0.05 * sr)]
    a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a)
    add(vo, a, l['start'], 1.0)

# ---- places on the timeline (same cut rule as ep02.py)
DAY = (cut('L18'), cut('L20'))                       # morning + the memory of Dad
KIT = [(cut('L10'), cut('L15')), (cut('L42'), cut('L43')), (cut('L54'), cut('L59'))]
PARK = (cut('L22'), cut('L40'))
PARK2 = (cut('L43'), cut('L50'))


def span_env(spans, fade=0.25):
    e = np.zeros(N)
    for a_, b_ in spans:
        e[at(a_):at(b_)] = 1
    return np.clip(smooth(e, fade * SR), 0, 1)


inside = span_env(KIT)
park = span_env([PARK, PARK2])
day = span_env([DAY])
street = np.clip(1 - inside - park - day, 0, 1)
# night street/park: crickets + air + lamp hum; inside: room tone + fridge; day: birds
n = rng.standard_normal(N)
cr = n - smooth(n, 12)
tt = np.arange(N) / SR
gate = (np.sin(2 * np.pi * 18 * tt) > 0.6) * (np.sin(2 * np.pi * 0.7 * tt) > -0.3)
amb += smooth(cr * gate, 3) * 0.018 * (street + park)
amb += smooth(n, 600) * 0.6 * (street + park * 1.2 + inside * 0.5)
hum = (np.sin(2 * np.pi * 120 * tt) * 0.6 + np.sin(2 * np.pi * 240 * tt) * 0.25 + np.sin(2 * np.pi * 360 * tt) * 0.12)
amb += hum * 0.012 * (street + park)
amb += np.sin(2 * np.pi * 55 * tt) * 0.006 * inside
for k in range(14):                                   # birds in the morning/memory
    t0 = DAY[0] + 0.3 + k * (DAY[1] - DAY[0] - 0.6) / 14 + rng.uniform(0, 0.2)
    d = 0.09
    f = 3200 + 900 * np.sin(np.linspace(0, 3, int(d * SR))) + rng.uniform(-300, 300)
    add(amb, np.sin(2 * np.pi * np.cumsum(f) / SR) * env(int(d * SR), 0.01, 0.05), t0, 0.03)

# ---- score: original procedural drone (A minor), swells in the park, cut for the silences
pad = sum(np.sin(2 * np.pi * f * tt + p) * g for f, g, p in ((55, 0.5, 0), (110, 0.35, 1), (130.8, 0.2, 2), (164.8, 0.18, 3), (82.4, 0.25, 4)))
lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * tt)
grow = np.clip((tt - PARK[0]) / (PARK[1] - PARK[0]), 0, 1) * park
mus += pad * lfo * (0.010 + 0.022 * grow + 0.006 * inside)
warm = sum(np.sin(2 * np.pi * f * tt) * g for f, g in ((220, 0.4), (277.2, 0.3), (329.6, 0.3)))   # A major, the memory
mus += warm * 0.012 * day

seg_click = noise(0.012) * env(int(0.012 * SR), 0.0005, 0.008)


def tick(t, g=0.5):
    add(fx, seg_click, t, g); add(fx, seg_click, t + 0.07, g * 0.6)
    add(fx, (tone(1200, 0.4) * 0.3 + tone(1800, 0.4) * 0.15) * env(int(0.4 * SR), 0.005, 0.35), t, 0.04)


def whistle(t, g=0.09):                               # two notes, low then high
    for k, f in enumerate((660, 990)):
        d = 0.42
        vib = f * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * np.arange(int(d * SR)) / SR))
        w = np.sin(2 * np.pi * np.cumsum(vib) / SR) + 0.08 * bandnoise(d, 2000, 6000)[:int(d * SR)]
        add(fx, w * env(int(d * SR), 0.04, 0.12), t + k * 0.5, g)


def bell(t, n_=1, g=0.12):
    for k in range(n_):
        d = 1.2
        b = sum(np.sin(2 * np.pi * f * np.arange(int(d * SR)) / SR) * a_ for f, a_ in ((2350, 0.6), (3720, 0.3), (5100, 0.15)))
        add(fx, b * np.exp(-np.arange(int(d * SR)) / SR * 4.0), t + k * 0.16 + rng.uniform(0, 0.03), g)


hb = np.zeros(int(0.9 * SR))
for off in (0.0, 0.22):
    s_ = boom(0.3, 70, 40)[:int(0.3 * SR)]; hb[int(off * SR):int(off * SR) + len(s_)] += s_


def heartbeat(t0, t1, p0=0.9, p1=0.55, g=0.35):
    t = t0
    while t < t1:
        add(fx, hb, t, g); t += p0 + (p1 - p0) * (t - t0) / max(1e-3, t1 - t0)


sting = lambda d=2.4: sum(tone(f, d) for f in (311.1, 329.6, 466.2)) * env(int(d * SR), 0.02, d * 0.65)

# ---- the hook: f0 hit, the stop lamp flickers, the man is gone, the bag drops, apples roll
add(fx, boom(2.2), 0.0, 0.55)
VAN = 27 / 30.0
for k in range(3):
    add(fx, bandnoise(0.06, 80, 900) * env(int(0.06 * SR), 0.002, 0.02), VAN - 0.2 + k * 0.07, 0.35)
add(fx, boom(0.5, 120, 50), VAN + 0.18, 0.5)          # bag thud
for k in range(3):
    add(fx, bandnoise(0.5, 200, 1200) * env(int(0.5 * SR), 0.05, 0.3), VAN + 0.25 + k * 0.12, 0.04)
tick(VAN + 0.1, 0.45)
add(fx, sting(1.8), cut('L01', 0.5), 0.05)
heartbeat(cut('L01', 0.5), cut('L05'), 0.8, 0.7, 0.25)
tick(cut('L02') + 0.05)
add(fx, sting(), cut('L04'), 0.06); add(fx, boom(2.5, 60, 25), cut('L04'), 0.6)
# L05-L09 the town's rules
add(fx, boom(3.0, 45, 35) * 0.6 + bandnoise(3.0, 60, 400) * 0.4, cut('L06'), 0.18)          # bus idling
add(fx, bandnoise(0.6, 1500, 7000) * env(int(0.6 * SR), 0.01, 0.4), tl('L06', 0.6), 0.12)   # door hiss
tick(tl('L06', 0.55))
for k in range(6):
    bell(cut('L07') + 0.15 + 0.3 * k, 1, 0.05)
bell(tl('L07', 0.52) + 0.05, 5, 0.1)
add(fx, sting(2.0), cut('L08'), 0.04)
# home
for k in range(4):
    add(fx, bandnoise(0.05, 800, 3000) * env(int(0.05 * SR), 0.002, 0.03), tl('L11', 0.35 + 0.1 * k), 0.08)   # stair taps
add(fx, boom(1.6, 70, 40), tl('L13'), 0.25)
tick(cut('L16') + 0.05)
add(fx, bandnoise(0.15, 300, 2500) * env(int(0.15 * SR), 0.005, 0.1), tl('L17', 0.6), 0.1)                      # mug on the step
whistle(tl('L19', 0.15), 0.08)
# Theo is gone; the park
add(fx, sting(2.6), cut('L20'), 0.06); add(fx, boom(2.0, 55, 30), cut('L20'), 0.4)
for k in range(10):
    add(fx, bandnoise(0.07, 100, 900) * env(int(0.07 * SR), 0.002, 0.05), cut('L22') + 0.15 + k * 0.29, 0.22)   # running steps
for k in range(7):
    add(fx, bandnoise(0.07, 100, 900) * env(int(0.07 * SR), 0.002, 0.05), cut('L25') + 0.1 + k * 0.25, 0.22)
for c in (('L24', 0), ('L25', 0.66), ('L29', 0), ('L31', 0), ('L34', 0), ('L34', 0.5), ('L36', 0.55)):
    tick(cut(*c) + 0.03, 0.55)
heartbeat(cut('L26'), tl('L29') - 0.45, 0.85, 0.5, 0.4)
heartbeat(tl('L29') + 0.6, cut('L39'), 0.55, 0.42, 0.42)
add(fx, boom(2.5, 60, 25), tl('L29'), 0.7); add(fx, sting(2.2), tl('L29'), 0.07)
br = bandnoise(1.6, 200, 2200) * np.sin(np.linspace(0, np.pi, int(1.6 * SR))) ** 2
for k in range(3):
    add(fx, br[:int(1.0 * SR)], tl('L30', 0.12 + 0.25 * k), 0.16)
bell(tl('L33', 0.25), 1, 0.16)
whistle(tl('L39', 0.35), 0.1)
for k in range(3):
    add(fx, boom(0.4, 90, 50), cut('L43') + 0.1 + k * 0.45, 0.35)                                  # heavy footsteps
add(fx, sting(3.0), cut('L43'), 0.08)
add(fx, boom(3.0, 50, 25), cut('L48'), 0.4)
for c in (('L49', 0), ('L49', 0.33), ('L49', 0.66)):
    tick(cut(*c) + 0.03, 0.55)
whistle(tl('L50') - 0.05, 0.12)
for k in range(9):
    add(fx, bandnoise(0.07, 100, 900) * env(int(0.07 * SR), 0.002, 0.05), cut('L50') + 0.4 + k * 0.24, 0.24)
tick(tl('L52', 0.45), 0.6)
add(fx, sting(2.6), cut('L58'), 0.08); add(fx, boom(2.6, 55, 25), cut('L58'), 0.6)
add(fx, boom(2.2), cut('L59'), 0.55); tick(cut('L59') + 0.05, 0.5)
# silences: the room drops out before "Four." and after "It didn't leave."
sil = np.ones(N)
for a_, b_ in ((tl('L29') - 0.55, tl('L29') - 0.02), (tl('L58', 0.95), cut('L59'))):
    sil[at(a_):at(b_)] = 0.0
sil = np.clip(smooth(sil, 0.06 * SR), 0, 1)
duck = 1 - 0.55 * np.clip(smooth(np.abs(vo) > 0.01, int(0.15 * SR)) * 1.0, 0, 1)
mix = vo * 1.0 + (amb + mus) * duck * sil + fx * np.maximum(sil, (tt > tl('L29') - 0.03))
mix[-int(0.12 * SR):] *= np.linspace(1, 0.6, int(0.12 * SR))
mix *= 0.5 / np.max(np.abs(mix))
sf.write(os.path.join(OUT, 'mix_raw.wav'), mix.astype(np.float32), SR, subtype='FLOAT')

# ---------------------------------------------------------------- captions (1-3 words, white + black outline, yellow keys)
Y, RD, G_, B = '&H00FFFF&', '&H3C3CFF&', '&H55FF66&', '&HFFB040&'
KEY = {'count': Y, 'counts': Y, 'counting': Y, 'counted': Y, 'two': Y, 'three': Y, 'one': Y, 'four': RD, 'five': RD, 'six': RD,
       'seven': RD, 'eight': RD, 'zero': G_, 'green': G_, "don't": RD, 'move': RD, 'something': RD, 'leaves': Y, 'more': Y,
       'frozen': B, 'night': B, 'nights': B, 'dark': B, 'bell': Y, 'whistle': Y, 'whistled': Y, 'dad': Y, "dad's": Y,
       'breathed': RD, 'them': RD, 'behind': RD, 'ran': Y, 'run': Y, 'nobody': RD, 'empty': B, 'pointing': RD}


def ts(x):
    return '%d:%02d:%05.2f' % (int(x // 3600), int(x % 3600 // 60), x % 60)


events = []
i = 0
while i < len(WORDS):
    g = [WORDS[i]]
    while len(g) < 3 and i + len(g) < len(WORDS) and WORDS[i + len(g)]['line'] == g[0]['line'] \\
            and not re.search(r'[,.!?]$', g[-1]['w']):
        g.append(WORDS[i + len(g)])
    i += len(g)
    b = WORDS[i]['s'] if i < len(WORDS) and WORDS[i]['line'] == g[0]['line'] else g[-1]['s'] + 0.6
    parts = []
    for w in g:
        core = re.sub(r"[^A-Za-z0-9']", '', w['w']).lower()
        disp = re.sub(r'[.,!?]+$', '', w['w'].upper())
        parts.append('{\\\\c%s}%s{\\\\c&HFFFFFF&}' % (KEY[core], disp) if core in KEY else disp)
    events.append((g[0]['s'], b, ' '.join(parts)))
events = [(max(0.0, a_), min(b_, events[k + 1][0]) if k + 1 < len(events) else b_, tx) for k, (a_, b_, tx) in enumerate(events)]
ass = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', 'WrapStyle: 2', 'ScaledBorderAndShadow: yes', '',
       '[V4+ Styles]',
       'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
       'Style: Cap,Oswald,112,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,1,0,1,9,5,2,90,230,520,1',
       'Style: Tag,Oswald,46,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,-1,0,0,0,100,100,6,0,1,4,0,8,90,90,170,1', '',
       '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
for a_, b_, tx in events:
    ass.append('Dialogue: 0,%s,%s,Cap,,0,0,0,,{\\\\fscx84\\\\fscy84\\\\t(0,80,\\\\fscx100\\\\fscy100)}%s' % (ts(a_), ts(b_), tx))
ass.append('Dialogue: 1,%s,%s,Tag,,0,0,0,,{\\\\fad(150,400)}IN THIS TOWN  \\\\N{\\\\fs34\\\\c&H33D6FF&}ASHWOOD \\u00b7 EPISODE 2' % (ts(0.0), ts(3.0)))
open(os.path.join(OUT, 'captions.ass'), 'w').write('\\n'.join(ass) + '\\n')

# ---------------------------------------------------------------- master
from scipy.signal import resample_poly
from scipy.ndimage import maximum_filter1d


def lufs(x):
    sf.write(os.path.join(OUT, '_m.wav'), x.astype(np.float32), SR, subtype='FLOAT')
    m = subprocess.run(['ffmpeg', '-hide_banner', '-i', os.path.join(OUT, '_m.wav'), '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    tail = m[m.rindex('Summary'):]
    return float(re.search(r'I:\\s+(-?[\\d.]+) LUFS', tail).group(1)), float(re.search(r'Peak:\\s+(-?[\\d.]+) dBFS', tail).group(1))


def limit(x, ceil_db=-2.0):
    """look-ahead peak limiter, true-peak detection at 4x"""
    c = 10 ** (ceil_db / 20)
    pk = np.abs(resample_poly(x, 4, 1)).reshape(-1, 4).max(1)[:len(x)]
    look = int(0.003 * SR)
    pk = maximum_filter1d(pk, 2 * look + 1)
    g = np.minimum(1.0, c / np.maximum(pk, 1e-9))
    rel = np.exp(-1 / (0.08 * SR))
    out = np.empty_like(g); cur = 1.0
    for i in range(len(g)):                        # instant attack (look-ahead window), smooth release
        cur = g[i] if g[i] < cur else g[i] + (cur - g[i]) * rel
        out[i] = cur
    return x * out


m = mix.copy()
for it in range(3):
    I, tp = lufs(m)
    m = limit(m * 10 ** ((-14.0 - I) / 20))
I, tp = lufs(m)
print('master loudness %.1f LUFS, true peak %.1f dBTP' % (I, tp))
sf.write(os.path.join(OUT, 'mix.wav'), m.astype(np.float32), SR, subtype='PCM_24')
os.remove(os.path.join(OUT, '_m.wav'))
''', 'post_body', 'exec'))
mp4 = os.path.join(OUT, 'itt-ep02-the-count.mp4')
vf = "eq=saturation=1.05:contrast=1.02,ass=%s:fontsdir=%s" % (os.path.join(OUT, 'captions.ass'), FONTDIR)
if FAST:   # Three.js frames: AgX base look + the Punchy grade Blender added (saturation/contrast)
    vf = "eq=saturation=1.14:contrast=1.05,ass=%s:fontsdir=%s" % (os.path.join(OUT, 'captions.ass'), FONTDIR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', os.path.join(FR, 'f_%04d.png'),
                '-i', os.path.join(OUT, 'mix.wav'), '-filter_complex', '[0:v]%s,format=yuv420p[v]' % vf,
                '-map', '[v]', '-map', '1:a', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'veryfast' if FAST else 'slow', '-crf', '16',
                '-tune', 'animation', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', mp4], check=True)
p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                    '-show_entries', 'format=duration', '-of', 'csv=p=0', mp4], capture_output=True, text=True).stdout.split()
from PIL import Image
_w, _h = Image.open(os.path.join(FR, 'f_0001.png')).size
print('ffprobe', p)
assert p[0].startswith('%d,%d' % (_w, _h)), p
