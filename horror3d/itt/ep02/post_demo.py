"""EP02 "The Count" 10 s demo post: VO + original procedural sound (numpy, no samples) + word-timed captions + encode.
   python3 post_demo.py <frames_dir> <out_dir>
Word timing: Kokoro gives no timestamps and the Whisper model host is blocked here, so words are timed from the
audio itself: each line's speech is split at its real pauses (energy gaps >= 70 ms), phrases are matched to the
punctuation, and words inside a phrase are spread by letter weight. Estimated, not recognised (see vo/words.json)."""
import os, sys, json, re, subprocess
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
FR, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
FONTDIR = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'studio', 'fonts'))
TL = json.load(open(os.path.join(HERE, 'vo', 'timing.json')))['lines']
LAST = 'L04'
TL = TL[:[l['key'] for l in TL].index(LAST) + 1]
END = TL[-1]['start'] + TL[-1]['dur'] + 0.35
SR = 48000
N = int(END * SR)
rng = np.random.default_rng(2002)


# ---------------------------------------------------------------- word timing from real pauses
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


vo = np.zeros(N); amb = np.zeros(N); fx = np.zeros(N)
for l in TL:
    a, sr = sf.read(l['file'])
    if a.ndim > 1:
        a = a.mean(1)
    a = a[int(l['trim'][0] * sr):int(l['trim'][1] * sr) + int(0.05 * sr)]
    a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a)
    add(vo, a, l['start'], 1.0)
# night: crickets (gated band noise chirps), distant air, the lamp's electrical hum
n = rng.standard_normal(N)
cr = n - smooth(n, 12)                                         # high-passed
gate = (np.sin(2 * np.pi * 18 * np.arange(N) / SR) > 0.6) * (np.sin(2 * np.pi * 0.7 * np.arange(N) / SR) > -0.3)
amb += smooth(cr * gate, 3) * 0.018
amb += smooth(n, 600) * 0.6
hum = (tone(120, END) * 0.6 + tone(240, END) * 0.25 + tone(360, END) * 0.12)[:N]
amb += hum * 0.012
cuts = [0.0] + [l['start'] - 0.08 for l in TL[1:]]
add(fx, boom(2.2), 0.0, 0.55)                                   # f0 hit: the rule
seg_click = rng.standard_normal(int(0.012 * SR)) * env(int(0.012 * SR), 0.0005, 0.008)
for k in range(2):                                              # the display ticks over at the insert
    add(fx, seg_click, cuts[1] + 0.05 + k * 0.09, 0.5)
add(fx, (tone(1200, 0.5) * 0.3 + tone(1800, 0.5) * 0.15) * env(int(0.5 * SR), 0.005, 0.45), cuts[1] + 0.05, 0.05)
hb = np.zeros(int(0.9 * SR))
for off in (0.0, 0.22):
    s = boom(0.3, 70, 40)[:int(0.3 * SR)]; hb[int(off * SR):int(off * SR) + len(s)] += s
t = cuts[2]
while t < END - 0.5:                                             # heartbeat from "don't move"
    add(fx, hb, t, 0.35); t += 0.85
sting = sum(tone(f, 2.4) for f in (311.1, 329.6, 466.2)) * env(int(2.4 * SR), 0.02, 1.6)
add(fx, sting, cuts[3], 0.06); add(fx, boom(2.5, 60, 25), cuts[3], 0.6)
duck = 1 - 0.55 * np.clip(smooth(np.abs(vo) > 0.01, int(0.15 * SR)) * 1.0, 0, 1)
mix = vo * 1.0 + amb * duck + fx
sf.write(os.path.join(OUT, 'mix_raw.wav'), mix.astype(np.float32), SR)

# ---------------------------------------------------------------- captions (1-3 words, white + black outline, yellow keys)
KEY = {'count': '&H00FFFF&', 'two': '&H00FFFF&', 'green': '&H55FF66&', "don't": '&H3C3CFF&', 'move': '&H3C3CFF&',
       'something': '&H3C3CFF&', 'leaves': '&H00FFFF&', 'more': '&H00FFFF&'}


def ts(x):
    return '%d:%02d:%05.2f' % (int(x // 3600), int(x % 3600 // 60), x % 60)


events = []
i = 0
while i < len(WORDS):
    g = [WORDS[i]]
    while len(g) < 3 and i + len(g) < len(WORDS) and WORDS[i + len(g)]['line'] == g[0]['line'] \
            and not re.search(r'[,.!?]$', g[-1]['w']):
        g.append(WORDS[i + len(g)])
    i += len(g)
    b = WORDS[i]['s'] if i < len(WORDS) and WORDS[i]['line'] == g[0]['line'] else g[-1]['s'] + 0.6
    parts = []
    for w in g:
        core = re.sub(r"[^A-Za-z0-9']", '', w['w']).lower()
        disp = re.sub(r'[.,!?]+$', '', w['w'].upper())
        parts.append('{\\c%s}%s{\\c&HFFFFFF&}' % (KEY[core], disp) if core in KEY else disp)
    events.append((g[0]['s'], b, ' '.join(parts)))
events = [(max(0.0, a_), min(b_, events[k + 1][0]) if k + 1 < len(events) else b_, tx) for k, (a_, b_, tx) in enumerate(events)]
ass = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', 'WrapStyle: 2', 'ScaledBorderAndShadow: yes', '',
       '[V4+ Styles]',
       'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
       'Style: Cap,Oswald,112,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,1,0,1,9,5,2,90,230,520,1',
       'Style: Tag,Oswald,46,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,-1,0,0,0,100,100,6,0,1,4,0,8,90,90,170,1', '',
       '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
for a_, b_, tx in events:
    ass.append('Dialogue: 0,%s,%s,Cap,,0,0,0,,{\\fscx84\\fscy84\\t(0,80,\\fscx100\\fscy100)}%s' % (ts(a_), ts(b_), tx))
ass.append('Dialogue: 1,%s,%s,Tag,,0,0,0,,{\\fad(150,400)}IN THIS TOWN  \\N{\\fs34\\c&H33D6FF&}ASHWOOD \u00b7 EPISODE 2' % (ts(0.0), ts(3.0)))
open(os.path.join(OUT, 'captions.ass'), 'w').write('\n'.join(ass) + '\n')

# ---------------------------------------------------------------- master
meas = subprocess.run(['ffmpeg', '-hide_banner', '-i', os.path.join(OUT, 'mix_raw.wav'), '-af',
                       'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(meas[meas.rindex('{'):meas.rindex('}') + 1])
ln = ('loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true'
      % (j['input_i'], j['input_tp'], j['input_lra'], j['input_thresh'], j['target_offset']))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(OUT, 'mix_raw.wav'), '-af', ln + ',aresample=48000',
                os.path.join(OUT, 'mix.wav')], check=True)
mp4 = os.path.join(OUT, 'itt-ep02-the-count-first10s.mp4')
vf = "eq=saturation=1.05:contrast=1.02,ass=%s:fontsdir=%s" % (os.path.join(OUT, 'captions.ass'), FONTDIR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', os.path.join(FR, 'f_%04d.png'),
                '-i', os.path.join(OUT, 'mix.wav'), '-filter_complex', '[0:v]%s,format=yuv420p[v]' % vf,
                '-map', '[v]', '-map', '1:a', '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-crf', '16',
                '-tune', 'animation', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', mp4], check=True)
p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                    '-show_entries', 'format=duration', '-of', 'csv=p=0', mp4], capture_output=True, text=True).stdout.split()
print('ffprobe', p, 'captions', len(events))
assert p[0].startswith('1080,1920'), p
