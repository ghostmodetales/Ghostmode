"""episode.json + audio/vo/*.wav  ->  timeline.json + timeline.js (window.EP), stdlib only.
python3 tools/timeline.py episodes/<id>"""
import sys, os, json, re, wave

MAX_WORDS = 3
CAP_W, CAP_GAP, CAP_STROKE, CAP_MAX, CAP_MIN = 764, 22, 16, 100, 60   # template caption box [86,1280,850,1460]
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts', 'Oswald-Bold.ttf')
def fit_size(words):
    from PIL import ImageFont
    for size in range(CAP_MAX, CAP_MIN - 1, -2):
        f = ImageFont.truetype(FONT, size)
        w = sum(f.getlength(x) for x in words) + CAP_GAP * (len(words) - 1) + CAP_STROKE + 34
        if w <= CAP_W: return size
    raise SystemExit('caption too long even at %dpx: %s' % (CAP_MIN, ' '.join(words)))
def wav_dur(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()

def anchor(expr, tl, end, dur):
    if isinstance(expr, (int, float)): return float(expr)
    m = re.fullmatch(r'\s*([A-Za-z_]\w*)\s*(?:([+-])\s*([\d.]+))?\s*', expr)
    if not m: raise SystemExit(f'bad anchor: {expr}')
    base = {'END': end, 'DUR': dur}.get(m.group(1), tl.get(m.group(1)))
    if base is None: raise SystemExit(f'unknown anchor: {expr}')
    return round(base + (float(m.group(3)) * (1 if m.group(2) == '+' else -1) if m.group(2) else 0), 3)

def main(ep_dir):
    ep = json.load(open(os.path.join(ep_dir, 'episode.json')))
    for w in ('roblox', 'minecraft'):
        if w in json.dumps(ep).lower(): raise SystemExit(f'banned word in episode copy: {w}')
    dur = {}; tl = {}; t = 0.0; subs = {k.lower(): v for k, v in ep.get('display_subs', {}).items()}
    for v in ep['vo']:
        p = os.path.join(ep_dir, 'audio', 'vo', v['key'] + '.wav')
        if not os.path.exists(p): raise SystemExit(f'missing voice file {p} (run tools/tts.py)')
        dur[v['key']] = round(wav_dur(p), 3)
    if ep.get('beats'):                       # silent format: the story is timed by named beats, VO is optional (outro only)
        for b in ep['beats']: tl[b['key']] = round(t, 3); t += b['dur']
    else:
        for v in ep['vo']:
            if v.get('outro'): continue
            tl[v['key']] = round(t, 3); t += dur[v['key']] + v['gap']
    END = round(t, 3); OUT = ep['outro']['dur']
    if OUT > 2.5: raise SystemExit('outro longer than 2.5 s')
    DUR = round(END + OUT, 3)
    for v in ep['vo']:
        if v.get('outro'):
            tl[v['key']] = round(END + .05, 3)
            if dur[v['key']] > OUT - .3: raise SystemExit('outro voice line too long for the outro')
    caps = []
    for v in ep['vo']:
        if v.get('outro') or v['key'] not in tl: continue
        ws = v['text'].split(); L = sum(len(w) + 1 for w in ws); x = tl[v['key']]; timed = []
        ls = dict(subs, **{k.lower(): x2 for k, x2 in v.get('subs', {}).items()})   # per-line overrides
        for w in ws:
            d = ls.get(w.lower(), w)
            if d: timed.append((round(x, 3), d))                                       # '' = merged into the previous word
            x += dur[v['key']] * (len(w) + 1) / L
        cur = []
        for i, (tw, w) in enumerate(timed):
            cur.append((tw, w))
            brk = len(cur) >= MAX_WORDS or (w[-1] in '.?!,' and not (len(cur) == 1 and len(w) <= 3)) or i == len(timed) - 1
            if brk:
                words = []
                for tw2, w2 in cur:
                    key = re.sub(r"[^\w#']", '', w2.lower())
                    words.append({'t': tw2, 'w': w2.upper(), 'c': ep['keywords'].get(key, 'ghost' if v.get('ghost') else 'white')})
                caps.append({'t0': cur[0][0], 'words': words, 'size': fit_size([w['w'] for w in words])}); cur = []
    for i, c in enumerate(caps):
        nxt = caps[i + 1]['t0'] if i + 1 < len(caps) else END
        c['t1'] = round(min(nxt, c['t0'] + 1.2, END), 3)
    rows = [dict(r, t=anchor(r['at'], tl, END, DUR)) for r in ep.get('rows', [])]
    sfx = [dict(s, t=anchor(s['at'], tl, END, DUR)) for s in ep['sfx']]
    out = dict(id=ep['id'], TL=tl, VO_DUR=dur, END=END, DUR=DUR, OUTRO=OUT, captions=caps, rows=rows, sfx=sfx,
               hook_title=ep['hook_title'], board_title=ep.get('board_title', ''), badge=ep['series_badge'], format=ep.get('format', 'ranking'), board_style=ep.get('board_style', ''), outro=ep['outro'], vo=ep['vo'], bed=ep['bed'])
    json.dump(out, open(os.path.join(ep_dir, 'timeline.json'), 'w'), indent=1)
    open(os.path.join(ep_dir, 'timeline.js'), 'w').write('window.EP = ' + json.dumps(out) + ';\n')
    print(f'END {END}  DUR {DUR}  captions {len(caps)}  TL {tl}')

if __name__ == '__main__': main(sys.argv[1])
