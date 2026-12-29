"""EP01 post: VO placement + original procedural score/SFX (numpy, no samples) + one-to-three-word captions (ASS, Oswald OFL)
+ light grade/grain + encode 1080x1920 H.264 High / AAC, -14 LUFS.   python3 post.py <frames_dir> <out_dir> [--audio-only]"""
import os, sys, json, re, subprocess, math
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
FR, OUT = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ('frames', 'out')
os.makedirs(OUT, exist_ok=True)
FONTDIR = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'studio', 'fonts'))
TL = json.load(open(os.path.join(HERE, 'vo', 'timing.json')))['lines']
S = {l['key']: l['start'] for l in TL}
E = {l['key']: l['start'] + l['dur'] for l in TL}
END = 97.0
SR = 48000
N = int(END * SR)
rng = np.random.default_rng(1987)
t_all = np.arange(N) / SR


def at(t):
    return int(t * SR)


def add(buf, sig, t, gain=1.0):
    i = at(t)
    if i < 0:
        sig, i = sig[-i:], 0
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[:j - i] * gain


def smooth(x, n):
    """moving average via cumulative sum (O(N))"""
    n = max(1, int(n))
    c = np.cumsum(np.concatenate([np.zeros(1), x]))
    y = (c[n:] - c[:-n]) / n
    pad = len(x) - len(y)
    return np.concatenate([np.full(pad // 2, y[0]), y, np.full(pad - pad // 2, y[-1])])


def env(n, a=0.005, r=0.2):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e


def lp_fast(x, fc):
    """FFT brick-ish low-pass with a smooth roll-off (fast, deterministic)"""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / fc) ** 4)
    return np.fft.irfft(X, len(x))


def hp_fast(x, fc):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (f / fc) ** 4 / (1 + (f / fc) ** 4)
    return np.fft.irfft(X, len(x))


def bp_fast(x, lo, hi):
    return hp_fast(lp_fast(x, hi), lo)


def noise(d):
    return rng.standard_normal(int(d * SR))


def tone(freq, d, phase=0.0):
    t = np.arange(int(d * SR)) / SR
    if callable(freq):
        ph = 2 * np.pi * np.cumsum(freq(t)) / SR
    else:
        ph = 2 * np.pi * freq * t
    return np.sin(ph + phase)


# ------------------------------------------------------------------ SFX library (original, synthesized)
def shutter():
    s = np.zeros(int(0.16 * SR))
    for k, (dt, g) in enumerate(((0.0, 1.0), (0.055, 0.7))):
        b = hp_fast(noise(0.012), 1800) * env(int(0.012 * SR), 0.0005, 0.01)
        i = int(dt * SR); s[i:i + len(b)] += b * g
    return s * 0.5


def flash_whine(d=0.5):
    w = tone(lambda t: 2500 + 9000 * (t / d), d) * env(int(d * SR), 0.01, d * 0.8) * 0.05
    pop = lp_fast(noise(0.08), 3000) * env(int(0.08 * SR), 0.001, 0.07) * 0.5
    out = np.zeros(int(max(d, 0.08) * SR)); out[:len(w)] += w; out[:len(pop)] += pop
    return out


def boom(d=2.2, f0=90, f1=32, g=1.0):
    t = np.arange(int(d * SR)) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 3.5)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)
    s += lp_fast(noise(d), 200) * np.exp(-t * 4) * 0.4
    return s * g


def cluster(d=2.0, base=(311.1, 329.6, 349.2, 466.2), g=0.12):
    t = np.arange(int(d * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * t + i) * (1 + 0.4 * np.sin(2 * np.pi * (5 + i) * t)) for i, f in enumerate(base))
    return s * env(len(t), 0.02, d * 0.7) * g


def swell(d=1.8, g=0.25):
    x = bp_fast(noise(d), 300, 4000)
    e = np.linspace(0, 1, len(x)) ** 3
    return x * e * g


def whirr(d=0.7):
    t = np.arange(int(d * SR)) / SR
    saw = ((t * 140) % 1.0) * 2 - 1
    s = bp_fast(saw + noise(d) * 0.3, 400, 3000) * (0.6 + 0.4 * np.sin(2 * np.pi * 22 * t))
    return s * env(len(t), 0.02, 0.15) * 0.12


def paper_slide(d=1.0):
    x = bp_fast(noise(d), 1500, 6000)
    e = np.sin(np.linspace(0, np.pi, len(x))) ** 0.7
    return x * e * 0.09


def heartbeat(n, bpm=72, g=0.6):
    beat = 60 / bpm
    out = np.zeros(int((n * beat + 0.5) * SR))
    for k in range(n):
        for dt, gg in ((0.0, 1.0), (0.22, 0.7)):
            th = boom(0.3, 70, 40, gg)
            add(out, th, k * beat + dt)
    return out * g


def crackle(d):
    out = lp_fast(noise(d), 600) * 0.05
    for i in range(int(d * 18)):
        tt = rng.uniform(0, d)
        c = hp_fast(noise(0.006), 2000) * env(int(0.006 * SR), 0.0003, 0.005) * rng.uniform(0.1, 0.35)
        j = int(tt * SR); out[j:j + len(c)] += c[:len(out) - j]
    return out * env(len(out), 0.3, 0.5)


def hum(d, f=120, g=0.03):
    t = np.arange(int(d * SR)) / SR
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)) * g * env(len(t), 0.05, 0.3)


def birds(d, n=9):
    out = np.zeros(int(d * SR))
    for i in range(n):
        tt = rng.uniform(0, d - 0.4)
        f0 = rng.uniform(3000, 4800)
        ch = tone(lambda t: f0 + 1400 * np.sin(2 * np.pi * 14 * t), 0.12) * env(int(0.12 * SR), 0.01, 0.06)
        for r in range(rng.integers(2, 4)):
            add(out, ch, tt + r * 0.15, 0.025)
    return out


def steps(n, every=0.4, g=0.18):
    out = np.zeros(int((n * every + 0.3) * SR))
    for k in range(n):
        add(out, boom(0.12, 140, 70, 1.0) + lp_fast(noise(0.12), 900) * np.exp(-np.arange(int(0.12 * SR)) / SR * 40) * 0.3, k * every, g)
    return out


def breath(d=0.6):
    x = bp_fast(noise(d), 300, 2500)
    return x * np.sin(np.linspace(0, np.pi, len(x))) * 0.12


MUSIC_NOTES = [  # an original music-box lullaby in A minor (MIDI, beats)
    (76, 1), (72, 1), (69, 1), (71, 1), (72, 2), (76, 1), (74, 1), (71, 1), (67, 1), (69, 2),
    (72, 1), (71, 1), (69, 1), (68, 1), (69, 3)]


def music_box(tempo=96, detune_drift=0.0, g=0.07):
    beat = 60 / tempo
    total = sum(b for _, b in MUSIC_NOTES) * beat + 2
    out = np.zeros(int(total * SR))
    t = 0
    for i, (m, b) in enumerate(MUSIC_NOTES):
        f = 440 * 2 ** ((m - 69) / 12) * (1 + detune_drift * i / len(MUSIC_NOTES))
        d = 1.6
        tt = np.arange(int(d * SR)) / SR
        s = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt) + 0.12 * np.sin(2 * np.pi * 4.01 * f * tt)) * np.exp(-tt * 2.6)
        add(out, s, t, g)
        t += b * beat
    return out


# ------------------------------------------------------------------ build stems
vo = np.zeros(N)
for l in TL:
    a, sr = sf.read(os.path.join(HERE, l['file']))
    if a.ndim > 1:
        a = a.mean(1)
    if sr != SR:
        idx = np.arange(0, len(a), sr / SR)
        a = np.interp(idx, np.arange(len(a)), a)
    a0, a1 = l['trim']
    seg = a[int(a0 * SR):int(a1 * SR)]
    add(vo, seg * env(len(seg), 0.004, 0.02), l['start'], 1.0)

bed = np.zeros(N)
# drone: two detuned low sines + filtered noise, slow breathing; louder at night and in the shop
t = t_all
lfo = 0.6 + 0.4 * np.sin(2 * np.pi * t / 9.0)
drone = (np.sin(2 * np.pi * 55 * t) + 0.6 * np.sin(2 * np.pi * 82.6 * t + 1) + 0.3 * np.sin(2 * np.pi * 110.4 * t)) * 0.05
drone += lp_fast(rng.standard_normal(N), 320) * 0.05
lev = np.full(N, 0.6)
for a_, b_, v in ((0, S['L09'], 0.9), (S['L09'], S['L17'], 0.35), (S['L17'], S['L26'], 1.0), (S['L26'], S['L28'], 0.45), (S['L28'], END, 1.0)):
    lev[at(a_):at(b_)] = v
lev = smooth(lev, SR)
bed += drone * lfo * lev
# music box: the birthdays (L09-L14), and slower + detuned over the last family photo (L31)
add(bed, music_box(96, 0.0, 0.06), S['L09'] + 0.2)
add(bed, music_box(72, -0.03, 0.055), S['L31'] - 0.3)
# rooms
add(bed, birds(S['L10'] - S['L09'], 7), S['L09'])
add(bed, birds(S['L17'] - S['L15'], 7), S['L15'])
add(bed, birds(S['L28'] - S['L26'], 5), S['L26'])
add(bed, birds(END - S['L31'], 6), S['L31'])
add(bed, hum(S['L05'] - S['L04'], 60, 0.015), S['L04'])
add(bed, hum(S['L09'] - S['L08'], 60, 0.015), S['L08'])
add(bed, hum(S['L21'] - S['L17'], 60, 0.015), S['L17'])

sfx = np.zeros(N)
def flash(t, big=False):
    add(sfx, shutter(), t - 0.06, 0.9)
    add(sfx, flash_whine(0.5), t, 1.0)
    if big:
        add(sfx, boom(2.5, 95, 30, 0.9), t)
flash(0.0, True)
add(sfx, swell(1.2, 0.18), S['L03'] + 1.2)
add(sfx, boom(1.8, 80, 30, 0.7), S['L03'] + 2.45)             # he turns his face to us
add(sfx, hum(1.6, 120, 0.04), S['L05'] + 0.7)                 # streetlights come on
add(sfx, shutter(), S['L05'] + 0.66, 0.4)
add(sfx, cluster(1.6, g=0.08), S['L06'] + 0.2)
add(sfx, swell(1.0, 0.15), S['L07'] + 0.3)
tb = S['L08'] + 3.3
add(sfx, crackle(E['L08'] + 0.7 - tb - 1.6), tb + 1.6, 1.0)
flash(S['L10'] - 0.4)
add(sfx, breath(0.6), S['L14'] + 0.8, 1.0)
flash(S['L16'] + 1.15)
add(sfx, cluster(2.0, (277.2, 293.7, 415.3), 0.07), S['L16'] + 1.7)
add(sfx, swell(1.6, 0.22), E['L18'] - 1.6)
add(sfx, boom(2.0, 70, 28, 0.6), E['L18'] + 0.05)
add(sfx, boom(1.4, 60, 30, 0.4), S['L19'] + 2.0)
add(sfx, cluster(2.4, g=0.09), S['L20'])
tf = S['L22'] - 0.75
add(sfx, shutter(), tf - 0.05, 1.0)                           # the click in the dark
add(sfx, whirr(0.7), tf + 0.1, 1.0)
add(sfx, flash_whine(0.5), tf, 0.8)
add(sfx, paper_slide(1.0), S['L22'] + 0.3, 1.0)
add(sfx, heartbeat(int((S['L26'] - S['L23']) / (60 / 72)), 72, 0.35), S['L23'])
add(sfx, swell(2.0, 0.2), S['L24'] - 0.2)
add(sfx, steps(6, 0.4, 0.14), S['L26'] + 0.1)
add(sfx, boom(2.2, 110, 30, 1.0), S['L28'])                   # no face (snap zoom)
add(sfx, cluster(2.2, g=0.11), S['L28'])
add(sfx, swell(0.6, 0.25), S['L30'] - 0.6)
add(sfx, boom(1.8, 95, 30, 0.8), S['L30'])
add(sfx, cluster(2.5, (233.1, 246.9, 261.6, 370.0), 0.1), S['L30'])
add(sfx, steps(4, 0.4, 0.12), S['L30'] + 1.6)
flash(E['L32'] + 0.45, True)

# duck the bed under the voice
vo_env = smooth(np.abs(vo), 0.05 * SR)
vo_env = np.clip(vo_env / (vo_env.max() + 1e-9) * 6, 0, 1)
vo_env = smooth(vo_env, 0.25 * SR)
duck = 1 - 0.55 * vo_env
mix = vo * 1.0 + bed * duck * 0.9 + sfx * (1 - 0.25 * vo_env)
mix[at(END - 0.6):] *= np.linspace(1, 0.0, N - at(END - 0.6)) ** 0.5     # tail fades into the loop
mix = np.tanh(mix * 1.2) / 1.2
sf.write(os.path.join(OUT, 'mix_raw.wav'), mix.astype(np.float32), SR)

# ------------------------------------------------------------------ captions (ASS)
KEY = {'guest': '&H2E2EFF&', 'photo': '&H33D6FF&', 'picture': '&H33D6FF&', 'pictures': '&H33D6FF&', 'face': '&H2E2EFF&',
       'rules': '&H33D6FF&', 'dark': '&HFFB45A&', 'room': '&HFFB45A&', 'front': '&H2E2EFF&', 'burns': '&H1E8CFF&',
       'twelve': '&H33D6FF&', '1987': '&H33D6FF&', 'me': '&H2E2EFF&', 'disappeared': '&H2E2EFF&', 'closer': '&H2E2EFF&',
       'asleep': '&HFFB45A&', 'look': '&HFFB45A&', 'ghost': '&HFFFFFF&', 'perfect': '&H33D6FF&', 'screamed': '&H2E2EFF&',
       'him': '&H2E2EFF&', 'extra': '&H33D6FF&'}
SUBS = {'Nineteen eighty-seven.': '1987.'}


def ts(x):
    h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
    return '%d:%02d:%05.2f' % (h, m, s)


events = []
for l in TL:
    text = l['text']
    for a_, b_ in SUBS.items():
        text = text.replace(a_, b_)
    words = text.split()
    w8 = [len(re.sub(r'[^A-Za-z0-9]', '', w)) + 1.5 + (4 if re.search(r'[.?!]$', w) and w not in ('Mr.', 'Mrs.', 'Dr.') else 0) + (6 if '...' in w else 0) + (2 if w.endswith(',') else 0) for w in words]
    tot = sum(w8)
    t0, dur = l['start'], l['dur']
    times, acc = [], 0
    for w in w8:
        times.append(t0 + dur * acc / tot); acc += w
    # group 1-3 words, break after punctuation
    groups, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        weak = w.lower().strip('.,?!') in ('a', 'an', 'the', 'of', 'to', 'in', 'my', 'his', 'her', 'on', 'at', 'and', 'every', 'one')
        if w in ('Mr.', 'Mrs.', 'Dr.'):
            continue
        if re.search(r'[.?!,]$', w) or (len(cur) >= 3 and not weak) or len(cur) == 4 or (len(cur) == 2 and len(w) > 7 and not weak):
            groups.append(cur); cur = []
    if cur:
        groups.append(cur)
    for gi, g in enumerate(groups):
        a_ = times[g[0]]
        b_ = times[groups[gi + 1][0]] if gi + 1 < len(groups) else t0 + dur + 0.25
        parts = []
        for i in g:
            w = words[i]
            core = re.sub(r'[^A-Za-z0-9]', '', w).lower()
            disp = w.upper().strip('"')
            disp = disp if disp.endswith('...') else re.sub(r'[.,]+$', '', disp)
            c = KEY.get(core)
            parts.append(('{\\c%s}' % c + disp + '{\\c&HFFFFFF&}') if c else disp)
        style = 'Pell' if l['who'] == 'p' else ('Mom' if l['who'] == 'm' else 'Cap')
        events.append((a_, b_, style, ' '.join(parts)))

ass = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', 'WrapStyle: 2', 'ScaledBorderAndShadow: yes', '',
       '[V4+ Styles]',
       'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
       'Style: Cap,Oswald,108,&H00FFFFFF,&H00FFFFFF,&H00101010,&H96000000,-1,0,0,0,100,100,1,0,1,8,4,2,90,90,520,1',
       'Style: Pell,Oswald,100,&H00C8F0FF,&H00FFFFFF,&H00101010,&H96000000,-1,-1,0,0,100,100,1,0,1,8,4,2,90,90,520,1',
       'Style: Mom,Oswald,100,&H00C8FFD8,&H00FFFFFF,&H00101010,&H96000000,-1,-1,0,0,100,100,1,0,1,8,4,2,90,90,520,1',
       'Style: Tag,Oswald,46,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,-1,0,0,0,100,100,6,0,1,4,0,8,90,90,170,1', '',
       '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
for a_, b_, st, tx in events:
    ass.append('Dialogue: 0,%s,%s,%s,,0,0,0,,{\\fscx86\\fscy86\\t(0,90,\\fscx100\\fscy100)}%s' % (ts(a_), ts(b_), st, tx))
ass.append('Dialogue: 1,%s,%s,Tag,,0,0,0,,{\\fad(150,400)}IN THIS TOWN  \\N{\\fs34\\c&H33D6FF&}ASHWOOD \u00b7 EPISODE 1' % (ts(0.15), ts(3.6)))
open(os.path.join(OUT, 'captions.ass'), 'w').write('\n'.join(ass) + '\n')
print('captions', len(events))
if '--audio-only' in sys.argv:
    sys.exit(0)

# ------------------------------------------------------------------ encode
SRC = ['-i', FR] if os.path.isfile(FR) else ['-framerate', '30', '-start_number', '1', '-i', os.path.join(FR, 'f_%04d.png')]
# two-pass loudness normalisation on the audio alone (fast), then mux
meas = subprocess.run(['ffmpeg', '-hide_banner', '-i', os.path.join(OUT, 'mix_raw.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json',
                       '-f', 'null', '-'], capture_output=True, text=True).stderr
m = json.loads(meas[meas.rindex('{'):meas.rindex('}') + 1])
ln = ('loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true'
      % (m['input_i'], m['input_tp'], m['input_lra'], m['input_thresh'], m['target_offset']))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(OUT, 'mix_raw.wav'), '-af', ln + ',aresample=48000',
                os.path.join(OUT, 'mix.wav')], check=True)
vf = ("noise=alls=2:allf=t,vignette=angle=0.55,eq=saturation=1.06:contrast=1.03,"
      "ass=%s:fontsdir=%s,fade=t=out:st=%.2f:d=0.18:color=white" % (os.path.join(OUT, 'captions.ass'), FONTDIR, E['L32'] + 0.5))
cmd = ['ffmpeg', '-v', 'error', '-y'] + SRC + [
       '-i', os.path.join(OUT, 'mix.wav'), '-filter_complex', '[0:v]%s,format=yuv420p[v]' % vf,
       '-map', '[v]', '-map', '1:a', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-crf', '18', '-tune', 'film',
       '-maxrate', '24M', '-bufsize', '48M',
       '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', os.path.join(OUT, 'itt-ep01-the-guest.mp4')]
subprocess.run(cmd, check=True)
p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0',
                    os.path.join(OUT, 'itt-ep01-the-guest.mp4')], capture_output=True, text=True).stdout.strip()
print('ffprobe', p)
assert p == '1080,1920', p
