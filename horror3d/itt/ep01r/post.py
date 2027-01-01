"""EP01r "The Guest" post (copied from EP06; owner brief 2027-01-01 premium refinement): VO + original procedural sound (numpy, no samples) + word-timed captions + encode.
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
END = (round((TL[-1]['start'] + TL[-1]['dur'] + 0.9) * 30)) / 30.0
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

# ---- places on the timeline (EP01r: ST porch, PS photo shop, BR bedroom, KT kitchen)
SHOP = [(cut('L02'), cut('L09')), (cut('L10'), cut('L14')), (tl('L16', 0.5), cut('L21'))]
ROOM = [(cut('L21'), cut('L26'))]
KITCH = [(cut('L26'), cut('L31'))]
DAY = (cut('L26'), cut('L31'))


def span_env(spans, fade=0.25):
    e = np.zeros(N)
    for a_, b_ in spans:
        e[at(a_):at(b_)] = 1
    return np.clip(smooth(e, fade * SR), 0, 1)


shop = span_env(SHOP); room = span_env(ROOM); kitch = span_env(KITCH)
inside = np.clip(shop + room + kitch, 0, 1)
street = np.clip(1 - inside, 0, 1)
n = rng.standard_normal(N)
tt = np.arange(N) / SR
amb += smooth(n, 600) * 0.6 * (street + inside * 0.5)                      # air / room tone
leaves = smooth(n, 40) - smooth(n, 400)
amb += leaves * 0.06 * street * (0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * tt))  # dusk breeze in the trees
amb += np.sin(2 * np.pi * 50 * tt) * 0.008 * shop + smooth(n, 12) * 0.002 * shop    # darkroom hum
clk = np.zeros(N)
for k in range(int(END)):
    i = at(k + 0.02); clk[i:i + 300] += np.sin(np.arange(300) * 0.9) * np.exp(-np.arange(300) / 60.0)
amb += clk * 0.05 * room                                                   # the bedroom clock
for k in range(12):                                                        # morning birds in the kitchen
    t0 = DAY[0] + 0.3 + k * (DAY[1] - DAY[0] - 0.6) / 12 + rng.uniform(0, 0.2)
    d = 0.09
    f = 3200 + 900 * np.sin(np.linspace(0, 3, int(d * SR))) + rng.uniform(-300, 300)
    add(amb, np.sin(2 * np.pi * np.cumsum(f) / SR) * env(int(d * SR), 0.01, 0.05), t0, 0.025)
day = span_env([DAY])
pad = sum(np.sin(2 * np.pi * f * tt + p) * g for f, g, p in ((73.4, 0.5, 0), (146.8, 0.35, 1), (174.6, 0.2, 2), (220.0, 0.18, 3), (110.0, 0.25, 4)))
lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * tt)
grow = np.clip(tt / max(1e-3, cut('L28')), 0, 1)
mus += pad * lfo * (0.010 + 0.024 * grow) * (1 - 0.35 * day)
# a music-box motif (original, procedural) for the birthday memories and the family photo
def mbox(t0, notes, step=0.32, g=0.05):
    for k, f in enumerate(notes):
        d = 0.9
        add(mus, (tone(f, d) + 0.3 * tone(2 * f, d)) * np.exp(-np.arange(int(d * SR)) / (0.25 * SR)), t0 + k * step, g)
MEL = (587.3, 523.3, 466.2, 440.0, 392.0, 440.0, 349.2, 392.0)
mbox(cut('L09'), MEL); mbox(cut('L27'), MEL[:6], 0.38, 0.04); mbox(cut('L31'), MEL, 0.34, 0.045)
sting = lambda d=2.4: sum(tone(f, d) for f in (293.7, 311.1, 440.0)) * env(int(d * SR), 0.02, d * 0.65)
hb = np.zeros(int(0.9 * SR))
for off in (0.0, 0.22):
    s_ = boom(0.3, 70, 40)[:int(0.3 * SR)]; hb[int(off * SR):int(off * SR) + len(s_)] += s_


def heartbeat(t0, t1, p0=0.9, p1=0.55, g=0.35):
    t = t0
    while t < t1:
        add(fx, hb, t, g); t += p0 + (p1 - p0) * (t - t0) / max(1e-3, t1 - t0)


def shutter(t, g=0.45):                                                    # camera shutter + flash whine
    add(fx, bandnoise(0.03, 1500, 8000) * env(int(0.03 * SR), 0.001, 0.02), t - 0.02, g)
    add(fx, bandnoise(0.05, 900, 5000) * env(int(0.05 * SR), 0.001, 0.04), t + 0.06, g * 0.8)
    d = 0.5; f = np.linspace(2000, 5200, int(d * SR))
    add(fx, np.sin(2 * np.pi * np.cumsum(f) / SR) * env(int(d * SR), 0.2, 0.2), t + 0.1, 0.012)


def steps(t0, n_, every, g=0.2):
    for k in range(n_):
        add(fx, bandnoise(0.07, 100, 900) * env(int(0.07 * SR), 0.002, 0.05), t0 + k * every, g)


def shots(tag_key, frac):
    return tl(tag_key, frac)


# hook: f0 shutter + flash, the Guest at the trees; Lily's smile drops; his head snaps, the black-hole face
add(fx, boom(1.4, 70, 40), 0.0, 0.35); shutter(0.05, 0.55)
SNAP = tl('L01', 0.62) + 0.3 * (tl('L02', 0.0) - tl('L01', 0.62))
add(fx, boom(2.2, 55, 26), SNAP - 0.06, 0.6); add(fx, sting(2.2), SNAP - 0.06, 0.07)
add(fx, sting(2.0), tl('L03', 0.75), 0.05)                                                   # "...the Guest."
add(fx, boom(0.8, 80, 50), cut('L05'), 0.25); add(fx, boom(0.8, 80, 50), cut('L06'), 0.28)   # each rule lands
add(fx, boom(1.6, 60, 30), cut('L07'), 0.45); add(fx, sting(2.4), cut('L07') + 0.2, 0.05)
crk = bandnoise(3.0, 800, 6000) * (rng.random(int(3.0 * SR)) > 0.9975) * 6 + bandnoise(3.0, 100, 600) * 0.15
add(fx, crk * env(int(3.0 * SR), 0.2, 0.8), tl('L08', 0.35), 0.35)                           # the print burns
shutter(cut('L09') + 0.9, 0.3)
for k, key in enumerate(('L10', 'L11', 'L12', 'L13')):                                        # each print, a harder hit
    add(fx, boom(0.9 + 0.3 * k, 75, 40), cut(key) + 0.02, 0.22 + 0.1 * k)
    add(fx, bandnoise(0.12, 2000, 7000) * env(int(0.12 * SR), 0.005, 0.1), cut(key), 0.05)   # paper slide
add(fx, sting(2.6), tl('L13', 0.5), 0.06)
heartbeat(cut('L15'), tl('L16', 0.4), 0.85, 0.5, 0.3)
shutter(cut('L16') + 0.2, 0.55)
add(fx, sting(3.0), tl('L18', 0.7), 0.06)                                                    # "then where is he?"
add(fx, boom(2.2, 50, 26), cut('L20'), 0.55); add(fx, sting(2.6), cut('L20'), 0.06)
steps(tl('L21', 0.6), 4, 0.55, 0.14)                                                          # in the hall
add(fx, bandnoise(0.9, 1500, 6000) * env(int(0.9 * SR), 0.1, 0.3), tl('L22', 0.3), 0.12)   # paper under the door
add(fx, boom(1.6, 60, 30), cut('L23'), 0.42); add(fx, sting(2.6), cut('L23') + 0.1, 0.06)
heartbeat(cut('L24'), cut('L26') - 0.4, 0.7, 0.42, 0.38)
add(fx, bandnoise(1.5, 200, 1500) * env(int(1.5 * SR), 0.6, 0.6), cut('L25'), 0.06)          # breathing, right beside her
add(fx, boom(1.6, 60, 30), cut('L28'), 0.5); add(fx, sting(2.6), cut('L28'), 0.07)           # "She had no face."
add(fx, boom(2.4, 50, 25), cut('L30'), 0.65); add(fx, sting(3.0), cut('L30'), 0.09)          # the scream
shutter(cut('L31') + 0.12, 0.5)
heartbeat(cut('L32'), END - 0.5, 0.5, 0.36, 0.4)
shutter(END - 0.48, 0.65); add(fx, boom(2.0, 60, 28), END - 0.45, 0.65); add(fx, sting(2.4), END - 0.45, 0.08)

# silence: everything drops out just before each turn
sil = np.ones(N)
for a_, b_ in ((cut('L16') - 0.3, cut('L16') + 0.05), (cut('L23') - 0.3, cut('L23') + 0.05), (cut('L28') - 0.35, cut('L28') + 0.02),
               (cut('L32') - 0.3, cut('L32') + 0.02)):
    sil[at(a_):at(b_)] = 0.0
sil = np.clip(smooth(sil, 0.06 * SR), 0, 1)
duck = 1 - 0.55 * np.clip(smooth(np.abs(vo) > 0.01, int(0.15 * SR)) * 1.0, 0, 1)
mix = vo * 1.0 + (amb + mus) * duck * sil + fx * np.maximum(sil, (tt > 1e9))
mix[-int(0.12 * SR):] *= np.linspace(1, 0.6, int(0.12 * SR))
mix *= 0.5 / np.max(np.abs(mix))
sf.write(os.path.join(OUT, 'mix_raw.wav'), mix.astype(np.float32), SR, subtype='FLOAT')

# ---------------------------------------------------------------- captions (1-3 words, white + black outline, yellow keys)
Y, RD, G_, B = '&H00FFFF&', '&H3C3CFF&', '&H55FF66&', '&HFFB040&'
KEY = {'photo': Y, 'photo.': Y, 'extra': RD, 'person': RD, 'guest.': RD, 'guest': RD, 'rules.': Y, 'dark.': B, 'never': RD,
       'room.': RD, 'front.': RD, 'burns': RD, 'birthday,': Y, 'trees.': Y, 'fence.': Y, 'lawn.': Y, 'steps.': RD, 'twelve.': Y,
       "wasn't": RD, 'where': RD, 'missing': RD, 'disappeared': RD, 'asleep.': RD, 'corner': RD, "didn't": Y, 'look.': Y,
       'fridge.': Y, 'hoodie,': B, 'face.': RD, 'perfect?': Y, 'normal': Y, 'screamed.': RD, 'through': RD, 'me.': RD}
WHO = {l['key']: l['who'] for l in TL}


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
    tx = ' '.join(parts)
    if WHO[g[0]['line']] != 'n':          # Pell / Mom: tinted italic
        tx = '{\\\\i1\\\\c&HC8E6FF&}' + tx.replace('{\\\\c&HFFFFFF&}', '{\\\\c&HC8E6FF&}')
    events.append((g[0]['s'], b, tx))
events = [(max(0.0, a_), min(b_, events[k + 1][0]) if k + 1 < len(events) else b_, tx) for k, (a_, b_, tx) in enumerate(events)]
ass = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', 'WrapStyle: 2', 'ScaledBorderAndShadow: yes', '',
       '[V4+ Styles]',
       'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
       'Style: Cap,Oswald,112,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,1,0,1,9,5,2,90,230,520,1',
       'Style: Tag,Oswald,46,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,-1,0,0,0,100,100,6,0,1,4,0,8,90,90,170,1', '',
       '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
for a_, b_, tx in events:
    ass.append('Dialogue: 0,%s,%s,Cap,,0,0,0,,{\\\\fscx84\\\\fscy84\\\\t(0,80,\\\\fscx100\\\\fscy100)}%s' % (ts(a_), ts(b_), tx))
ass.append('Dialogue: 1,%s,%s,Tag,,0,0,0,,{\\\\fad(150,400)}IN THIS TOWN  \\\\N{\\\\fs34\\\\c&H33D6FF&}ASHWOOD \\u00b7 EPISODE 1' % (ts(0.0), ts(3.0)))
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
mp4 = os.path.join(OUT, 'itt-ep01-the-guest.mp4')
vf = "eq=saturation=1.05:contrast=1.02,ass=%s:fontsdir=%s" % (os.path.join(OUT, 'captions.ass'), FONTDIR)
if FAST:   # Three.js frames: AgX base look + the Punchy grade Blender added (saturation/contrast)
    vf = "eq=saturation=1.2:contrast=1.08:gamma=1.02,unsharp=5:5:0.35:5:5:0,ass=%s:fontsdir=%s" % (os.path.join(OUT, 'captions.ass'), FONTDIR)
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
