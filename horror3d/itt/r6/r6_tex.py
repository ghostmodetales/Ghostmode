"""Ghostmode R6-style avatar textures (system python3 + PIL). ORIGINAL art, painted procedurally.
Writes assets/r6/<char>_<part>.png (box UV layout, see BOX) and <char>_face_<style>.png (5x5 HD expression atlas).
python3 r6_tex.py [char ...]"""
from PIL import Image, ImageDraw, ImageFilter
import json, math, os, random, sys
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'r6')
os.makedirs(OUT, exist_ok=True)
PX = 512                 # pixels per stud (v3: 384 -> 512, sharp in close-ups)
SS = 2                   # supersample
# part dims in studs (w, d, h)
DIMS = dict(torso=(2, 1, 2), arm=(1, 1, 2), leg=(1, 1, 2))

def layout(dims):
    """regions (x, y, w, h) in px for front/back/left/right/top/bottom; left = character's own left (+X side)"""
    w, d, h = [v * PX for v in dims]
    R = {}
    R['front'] = (0, 0, w, h); R['back'] = (w, 0, w, h)
    R['left'] = (2 * w, 0, d, h); R['right'] = (2 * w + d, 0, d, h)
    R['top'] = (0, h, w, d); R['bottom'] = (w, h, w, d)
    W = 2 * w + 2 * d; H = h + d
    return R, (W, H)

def BOX():
    return {k: layout(v) for k, v in DIMS.items()}

def noise_over(im, amt=6, seed=1):
    """fine colour noise (numpy, v3: fast at 512 px/stud)"""
    import numpy as np
    W, H = im.size
    n = Image.effect_noise((W // 2, H // 2), 40).resize((W, H)).filter(ImageFilter.GaussianBlur(1))
    a = np.asarray(im).astype(np.float32)
    k = (np.asarray(n).astype(np.float32) - 128) / 128 * amt
    a[..., :3] = np.clip(a[..., :3] + k[..., None], 0, 255)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')

def weave_over(im, kind='plain', amt=0.06, skin=None):
    """v3 fabric micro-structure baked into the colour map: knit (ribs + stitch rows), twill (denim diagonals),
    plain (fine crosshatch). Skin-coloured pixels (hands, necks) are left smooth."""
    import numpy as np
    if not kind:
        return im
    a = np.asarray(im).astype(np.float32)
    H, W = a.shape[:2]
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    if kind == 'knit':
        f = 0.6 * np.cos(2 * np.pi * x / 7.0) + 0.4 * np.cos(2 * np.pi * (y + 2.5 * np.abs(((x % 7) - 3.5) / 3.5)) / 5.0)
    elif kind == 'twill':
        f = 0.75 * np.cos(2 * np.pi * (x + y) / 6.0) + 0.25 * np.cos(2 * np.pi * (x - y) / 23.0)
    else:
        f = 0.5 * (np.cos(2 * np.pi * x / 4.0) + np.cos(2 * np.pi * y / 4.0))
    m = np.ones((H, W), np.float32)
    if skin is not None:
        d = np.sqrt(((a[..., :3] - np.array(skin[:3], np.float32)) ** 2).sum(-1))
        m = np.clip((d - 22) / 18, 0, 1)
    a[..., :3] = np.clip(a[..., :3] * (1 + amt * f * m)[..., None], 0, 255)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')

def shade(c, f): return tuple(max(0, min(255, int(v * f))) for v in c[:3]) + ((c[3],) if len(c) > 3 else (255,))

class Painter:
    def __init__(self, part):
        self.R, (W, H) = layout(DIMS[part])
        self.im = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 255)); self.d = ImageDraw.Draw(self.im)
    def reg(self, name):
        x, y, w, h = self.R[name]; return x * SS, y * SS, w * SS, h * SS
    def fill(self, name, col, grad=0.0):
        x, y, w, h = self.reg(name)
        for i in range(h):
            f = 1.0 + grad * (0.5 - i / h)
            self.d.line([(x, y + i), (x + w, y + i)], fill=shade(col, f))
    def rect(self, name, u0, v0, u1, v1, col, **kw):     # u,v in 0..1 of region, v from top
        x, y, w, h = self.reg(name)
        self.d.rectangle([x + u0 * w, y + v0 * h, x + u1 * w, y + v1 * h], fill=col, **kw)
    def poly(self, name, pts, col, outline=None, width=1):
        x, y, w, h = self.reg(name)
        self.d.polygon([(x + u * w, y + v * h) for u, v in pts], fill=col, outline=outline, width=width * SS)
    def line(self, name, pts, col, width=3, dash=0):
        x, y, w, h = self.reg(name)
        P = [(x + u * w, y + v * h) for u, v in pts]
        if not dash:
            self.d.line(P, fill=col, width=width * SS, joint='curve'); return
        for (a, b) in zip(P, P[1:]):
            L = math.dist(a, b); n = max(1, int(L / (dash * SS * 2)))
            for k in range(n):
                t0, t1 = k / n, (k + 0.5) / n
                self.d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=col, width=width * SS)
    def ell(self, name, cu, cv, ru, rv, col, outline=None, width=1):
        x, y, w, h = self.reg(name)
        self.d.ellipse([x + (cu - ru) * w, y + (cv - rv) * h, x + (cu + ru) * w, y + (cv + rv) * h], fill=col, outline=outline, width=width * SS)
    def ribs(self, name, v0, v1, col, n=24):
        self.rect(name, 0, v0, 1, v1, col)
        for k in range(n + 1):
            self.line(name, [(k / n, v0), (k / n, v1)], shade(col, 0.82), 2)
        self.line(name, [(0, v0), (1, v0)], shade(col, 0.7), 3)
    def save(self, path, amt=5, seed=1, weave='plain', skin=None):
        im = self.im.resize((self.im.width // SS, self.im.height // SS), Image.LANCZOS)
        weave_over(noise_over(im, amt, seed), weave, skin=skin).save(path)

SIDES = ('front', 'back', 'left', 'right')

# ------------------------------------------------------------------ garments
ACCENT = {}               # v3: per-texture colours the 3D accessories must match (hood, strings, soles) -> accent.json

def _accent(char, **kw):
    ACCENT.setdefault(char, {}).update({k: [round(c / 255.0, 4) for c in v[:3]] for k, v in kw.items()})
    path = f'{OUT}/accent.json'
    old = json.load(open(path)) if os.path.exists(path) else {}
    old.update(ACCENT); json.dump(old, open(path, 'w'), indent=1)

def hoodie(char, col, string=(240, 240, 236), logo=True, hand=(245, 205, 160)):
    _accent(char, hood=col, string=string)
    t = Painter('torso')
    for s in SIDES + ('top', 'bottom'):
        t.fill(s, col, grad=0.16 if s in SIDES else 0)
    for s in SIDES:
        t.ribs(s, 0.88, 1.0, shade(col, 0.9), n=18 if s in ('front', 'back') else 9)
    # hood opening + drawstrings (front)
    t.poly('front', [(0.22, 0), (0.5, 0.2), (0.78, 0), (0.68, 0), (0.5, 0.12), (0.32, 0)], shade(col, 0.62))
    t.line('front', [(0.22, 0), (0.5, 0.2), (0.78, 0)], shade(col, 1.18), 5)
    for u, L in ((0.42, 0.42), (0.58, 0.36)):            # v3: soft cord shadow; the cords themselves are 3D (r6.accessories)
        t.line('front', [(u + 0.012, 0.14), (u + 0.004, L + 0.03)], shade(col, 0.8), 9)
    # kangaroo pocket
    pk = [(0.2, 0.86), (0.27, 0.56), (0.73, 0.56), (0.8, 0.86)]
    t.poly('front', pk, shade(col, 0.95), outline=shade(col, 0.7), width=3)
    t.line('front', [(0.23, 0.84), (0.29, 0.585), (0.71, 0.585), (0.77, 0.84)], shade(col, 1.25), 2, dash=6)
    t.line('front', [(0.2, 0.86), (0.27, 0.56)], shade(col, 0.55), 5); t.line('front', [(0.8, 0.86), (0.73, 0.56)], shade(col, 0.55), 5)
    if logo:   # Boo, the channel mascot, as a small chest print
        t.ell('front', 0.7, 0.28, 0.075, 0.08, (246, 246, 250), outline=shade(col, 0.6), width=2)
        t.rect('front', 0.625, 0.28, 0.775, 0.36, (246, 246, 250))
        for k in range(4):
            t.ell('front', 0.643 + k * 0.038, 0.36, 0.019, 0.02, (246, 246, 250))
        t.ell('front', 0.678, 0.27, 0.012, 0.018, (30, 30, 40)); t.ell('front', 0.722, 0.27, 0.012, 0.018, (30, 30, 40))
    # hood on the back
    t.poly('back', [(0.18, 0), (0.24, 0.32), (0.5, 0.42), (0.76, 0.32), (0.82, 0)], shade(col, 0.9), outline=shade(col, 0.66), width=3)
    t.line('back', [(0.5, 0.42), (0.5, 0.88)], shade(col, 0.82), 3)
    for s in ('left', 'right'):
        t.line(s, [(0.5, 0), (0.5, 0.88)], shade(col, 0.78), 3)
    t.ell('top', 0.5, 0.5, 0.3, 0.42, shade(col, 0.6))
    t.save(f'{OUT}/{char}_torso.png', 5, 2, weave='knit')
    a = Painter('arm')
    for s in SIDES + ('top',):
        a.fill(s, col, grad=0.14 if s in SIDES else 0)
    for s in SIDES:
        a.ribs(s, 0.7, 0.8, shade(col, 0.9), n=8)
        a.rect(s, 0, 0.8, 1, 1, hand)                     # hand
        a.line(s, [(0, 0.8), (1, 0.8)], shade(hand, 0.8), 3)
    a.line('back', [(0.5, 0), (0.5, 0.7)], shade(col, 0.8), 3)
    for v in (0.22, 0.4, 0.55):                           # sleeve folds
        a.line('front', [(0.1, v), (0.5, v + 0.03), (0.9, v - 0.01)], shade(col, 0.88), 4)
    a.fill('bottom', hand)
    a.save(f'{OUT}/{char}_arm.png', 4, 3, weave='knit', skin=hand)

def jeans(char, col=(66, 92, 138), shoe=(244, 244, 240), stripe=(214, 52, 52), sole=(120, 120, 124)):
    _accent(char, shoe=shoe, sole=sole)
    l = Painter('leg')
    for s in SIDES + ('top',):
        l.fill(s, col, grad=0.12 if s in SIDES else 0)
    for s in SIDES:
        l.rect(s, 0, 0.8, 1, 0.97, shoe); l.rect(s, 0, 0.94, 1, 1, sole)
        l.line(s, [(0, 0.8), (1, 0.8)], shade(col, 0.55), 6)             # cuff shadow
        l.rect(s, 0, 0.75, 1, 0.8, shade(col, 0.9))                       # cuff
    l.line('left', [(0.12, 0.86), (0.88, 0.9)], stripe, 10); l.line('right', [(0.12, 0.9), (0.88, 0.86)], stripe, 10)
    l.rect('front', 0.15, 0.81, 0.85, 0.84, shade(shoe, 0.9))           # laces
    for k in range(4):
        l.line('front', [(0.3, 0.815 + k * 0.004), (0.7, 0.835 - k * 0.004)], (200, 200, 200), 2)
    l.line('left', [(0.5, 0), (0.5, 0.75)], (214, 170, 92), 2, dash=5); l.line('right', [(0.5, 0), (0.5, 0.75)], (214, 170, 92), 2, dash=5)
    l.line('front', [(0.15, 0.02), (0.45, 0.14), (0.85, 0.1)], (214, 170, 92), 2, dash=5)   # pocket stitch
    l.ell('front', 0.5, 0.48, 0.3, 0.06, shade(col, 1.12))                                    # knee wear
    l.fill('bottom', sole)
    l.save(f'{OUT}/{char}_leg.png', 6, 4, weave='twill', skin=shoe)


def sleeves(char, col, hand, cuff=None, roll=False, folds=True):
    a = Painter('arm')
    for s in SIDES + ('top',):
        a.fill(s, col, grad=0.14 if s in SIDES else 0)
    for s in SIDES:
        end = 0.62 if roll else 0.8
        if roll:
            a.rect(s, 0, 0.55, 1, 0.64, shade(col, 0.85)); a.line(s, [(0, 0.595), (1, 0.595)], shade(col, 0.65), 3)
            a.rect(s, 0, 0.64, 1, 1, hand)
        else:
            if cuff: a.rect(s, 0, 0.72, 1, 0.8, cuff)
            a.rect(s, 0, 0.8, 1, 1, hand)
        a.line(s, [(0, end if roll else 0.8), (1, end if roll else 0.8)], shade(hand, 0.8), 3)
    if folds:
        for v in (0.25, 0.45):
            a.line('front', [(0.1, v), (0.5, v + 0.03), (0.9, v - 0.01)], shade(col, 0.86), 4)
    a.fill('bottom', hand)
    return a

def plaid(p, s, c1, c2, n=6):
    """v3 real tartan (numpy, blended): wide dark bands both ways (darker where they cross),
    thin cream over-check lines, twill diagonal. Replaces the old alpha-rect grid that drew solid dots."""
    import numpy as np
    x, y, w, h = p.reg(s)
    box = (int(x), int(y), int(x + w), int(y + h))
    reg = np.asarray(p.im.crop(box)).astype(np.float32)
    H_, W_ = reg.shape[:2]
    per = W_ / n if s in ('front', 'back') else W_ / max(1, n // 2)
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    bx = ((xx % per) < per * 0.38).astype(np.float32)
    by = ((yy % per) < per * 0.38).astype(np.float32)
    lx = (np.abs((xx % per) - per * 0.69) < per * 0.025).astype(np.float32)
    ly = (np.abs((yy % per) - per * 0.69) < per * 0.025).astype(np.float32)
    base = np.array(c1[:3], np.float32); dark = np.array(c2[:3], np.float32); cream = np.array((232, 214, 190), np.float32)
    k = (0.5 * bx + 0.5 * by)[..., None]                    # 0, 0.5, 1 (crossing)
    col = base * (1 - k) + dark * k
    col = col * (1 - 0.06 * np.cos(2 * np.pi * (xx + yy) / 5.0))[..., None]
    ln = np.clip(lx + ly, 0, 1)[..., None] * 0.7
    col = col * (1 - ln) + cream * ln
    reg[..., :3] = col
    p.im.paste(Image.fromarray(np.clip(reg, 0, 255).astype(np.uint8), 'RGBA'), box[:2])

def top_generic(char, kind, col, hand, **o):
    t = Painter('torso')
    for s in SIDES + ('top', 'bottom'):
        t.fill(s, col, grad=0.14 if s in SIDES else 0)
    if kind == 'cardigan':
        under = o['under']
        t.poly('front', [(0.38, 0), (0.62, 0), (0.58, 1), (0.42, 1)], under)
        t.poly('front', [(0.36, 0.0), (0.5, 0.22), (0.64, 0.0)], shade(under, 0.9))
        for e in (0.4, 0.6):
            t.line('front', [(e, 0), (e - (0.02 if e < 0.5 else -0.02), 1)], shade(col, 0.7), 5)
        for k in range(4):
            t.ell('front', 0.385, 0.3 + k * 0.17, 0.018, 0.018, (232, 220, 196))
        for s in SIDES:
            t.ribs(s, 0.9, 1.0, shade(col, 0.88), n=16)
        t.rect('front', 0.13, 0.62, 0.3, 0.64, shade(col, 0.75)); t.rect('front', 0.7, 0.62, 0.87, 0.64, shade(col, 0.75))
        a = sleeves(char, col, hand, cuff=shade(col, 0.85))
    elif kind == 'flannel':
        c2 = o['c2']
        for s in SIDES + ('top',):
            plaid(t, s, col, c2)
        t.poly('front', [(0.34, 0), (0.5, 0.16), (0.66, 0)], o.get('tee', (40, 40, 44)))
        t.poly('front', [(0.3, 0), (0.42, 0.14), (0.5, 0.06)], shade(col, 0.8)); t.poly('front', [(0.7, 0), (0.58, 0.14), (0.5, 0.06)], shade(col, 0.8))
        t.line('front', [(0.5, 0.16), (0.5, 1)], shade(col, 0.6), 3)
        for k in range(5):
            t.ell('front', 0.52, 0.24 + k * 0.16, 0.012, 0.012, (230, 230, 220))
        t.rect('front', 0.16, 0.24, 0.36, 0.36, shade(col, 0.85)); t.line('front', [(0.16, 0.24), (0.36, 0.24)], shade(col, 0.6), 3)
        a = sleeves(char, col, hand, roll=True)
        for s in SIDES:
            plaid(a, s, col, c2, n=3)
            a.rect(s, 0, 0.55, 1, 0.64, shade(col, 0.85)); a.rect(s, 0, 0.64, 1, 1, hand)
    elif kind == 'vest':
        shirt, vest, tie = o['shirt'], col, o['tie']
        for s in SIDES + ('top',):
            t.fill(s, shirt, grad=0.08)
        t.poly('front', [(0, 0.05), (0.34, 0.05), (0.5, 0.42), (0.66, 0.05), (1, 0.05), (1, 0.95), (0.6, 1), (0.5, 0.95), (0.4, 1), (0, 0.95)], vest)
        for s in ('back', 'left', 'right'):
            t.rect(s, 0, 0.05, 1, 0.95, shade(vest, 0.95))
        for k in range(4):
            t.ell('front', 0.5, 0.5 + k * 0.11, 0.016, 0.016, (200, 170, 90))
        t.rect('front', 0.14, 0.36, 0.3, 0.38, shade(vest, 0.7))
        t.line('front', [(0.2, 0.36), (0.18, 0.44)], (210, 180, 90), 2)              # watch chain
        t.poly('front', [(0.42, 0.02), (0.5, 0.07), (0.58, 0.02), (0.58, 0.12), (0.5, 0.07), (0.42, 0.12)], tie)
        a = sleeves(char, shirt, hand, cuff=(235, 235, 230))
    elif kind == 'suit':
        shirt, tie = o['shirt'], o['tie']
        t.poly('front', [(0.36, 0), (0.64, 0), (0.5, 0.5)], shirt)
        t.poly('front', [(0.47, 0.03), (0.53, 0.03), (0.55, 0.36), (0.5, 0.45), (0.45, 0.36)], tie)
        t.line('front', [(0.36, 0), (0.5, 0.5), (0.64, 0)], shade(col, 1.6), 3)
        t.poly('front', [(0.3, 0), (0.36, 0), (0.5, 0.5), (0.42, 0.34)], shade(col, 1.25))
        t.poly('front', [(0.7, 0), (0.64, 0), (0.5, 0.5), (0.58, 0.34)], shade(col, 1.25))
        for k in range(2):
            t.ell('front', 0.52, 0.62 + k * 0.14, 0.014, 0.014, shade(col, 1.8))
        t.rect('front', 0.12, 0.7, 0.32, 0.72, shade(col, 1.4)); t.rect('front', 0.68, 0.7, 0.88, 0.72, shade(col, 1.4))
        a = sleeves(char, col, hand, cuff=shirt)
    wv = 'knit' if kind == 'cardigan' else 'plain'
    t.save(f'{OUT}/{char}_torso.png', 5, 2, weave=wv, skin=hand)
    a.save(f'{OUT}/{char}_arm.png', 4, 3, weave=wv, skin=hand)

def trousers(char, col, shoe=(60, 40, 28), sole=(30, 26, 24), crease=True):
    _accent(char, shoe=shoe, sole=sole)
    l = Painter('leg')
    for s in SIDES + ('top',):
        l.fill(s, col, grad=0.1 if s in SIDES else 0)
    for s in SIDES:
        l.rect(s, 0, 0.84, 1, 0.96, shoe); l.rect(s, 0, 0.955, 1, 1, sole)
        l.line(s, [(0, 0.84), (1, 0.84)], shade(col, 0.55), 6)
        l.ell(s, 0.5, 0.86, 0.3, 0.02, shade(shoe, 1.5))
    if crease:
        l.line('front', [(0.5, 0.02), (0.5, 0.82)], shade(col, 1.15), 2); l.line('back', [(0.5, 0.02), (0.5, 0.82)], shade(col, 0.85), 2)
    l.line('left', [(0.5, 0), (0.5, 0.82)], shade(col, 0.8), 2); l.line('right', [(0.5, 0), (0.5, 0.82)], shade(col, 0.8), 2)
    l.fill('bottom', sole)
    l.save(f'{OUT}/{char}_leg.png', 5, 4, weave='plain', skin=shoe)

# ------------------------------------------------------------------ faces (decal style, original) v2: 5x5 HD atlas
EXPR = ['neutral', 'smile', 'happy', 'worried', 'scared', 'shock', 'sad', 'angry',
        'suspicious', 'blink', 'talk_a', 'talk_o', 'look_l', 'look_r', 'terrified', 'relief',
        'panic', 'confused', 'horrified', 'scream', 'cry', 'dread', 'gasp', 'uneasy', 'blank']
GRID = 5                   # atlas = GRID x GRID cells (r6.py reads this from layout.json)
FS = 3                     # drawing supersample per logical unit (cell = 512 units)
ATLAS = 6144               # v3: output atlas size -> ~1230 px per expression (sharp ECUs)

# eye: rx, ry, pupil dx, dy, pupil scale     brows: (inner dy, outer dy) or (L inner, L outer, R inner, R outer)
EYE = dict(neutral=(30, 44, 0, 0, 1), smile=(30, 40, 0, 0, 1), happy=(30, 0, 0, 0, 1), worried=(32, 46, 0, 4, 0.95),
           scared=(36, 52, 0, 0, 0.7), shock=(40, 58, 0, 0, 0.5), sad=(30, 38, 0, 6, 1), angry=(30, 32, 0, 0, 0.9),
           suspicious=(30, 20, 6, 0, 1), blink=(30, 0, 0, 0, 1), talk_a=(30, 44, 0, 0, 1), talk_o=(32, 46, 0, 0, 0.9),
           look_l=(30, 44, -10, 0, 1), look_r=(30, 44, 10, 0, 1), terrified=(40, 60, 0, 6, 0.45), relief=(30, 0, 0, 0, 1),
           panic=(44, 64, 0, -2, 0.32), confused=(31, 44, -6, -4, 1), horrified=(42, 60, 0, 2, 0.3), scream=(34, 40, 0, 0, 0.4),
           cry=(34, 48, 0, 6, 0.8), dread=(32, 42, 13, 5, 0.75), gasp=(38, 56, 0, 0, 0.6), uneasy=(30, 30, -12, 2, 0.9), blank=None)
BROW = dict(neutral=(0, 0), smile=(-2, -2), happy=(-4, -4), worried=(-14, 8), scared=(-18, 6), shock=(-22, -14),
            sad=(-12, 10), angry=(14, -10), suspicious=(8, -6), blink=(0, 0), talk_a=(-2, -2), talk_o=(-6, -4),
            look_l=(0, 0), look_r=(0, 0), terrified=(-20, 10), relief=(-6, -2),
            panic=(-30, 2), confused=(-20, -16, 10, 4), horrified=(-26, 12), scream=(-24, 6), cry=(-20, 12),
            dread=(-16, 6), gasp=(-24, -10), uneasy=(-6, 4, 4, -2))
FEAR = ('scared', 'terrified', 'panic', 'horrified', 'scream', 'cry', 'dread', 'gasp', 'shock')

def face_cell(d, ox, oy, e, style, iris, brow_c, ink=(28, 22, 24, 255), blush=(240, 130, 140, 120), extra=()):
    S = FS
    def P(x, y): return (ox + x * S, oy + y * S)
    def ell(cx, cy, rx, ry, **kw):
        if 'width' in kw: kw['width'] = int(kw['width'])
        d.ellipse([P(cx - rx, cy - ry), P(cx + rx, cy + ry)], **kw)
    def W(w): return int(w * S)
    E = EYE[e]
    if E is None:              # 'blank': no face at all (the photo twist)
        return
    if 'guest' in extra:       # the Guest: no features, only shadows where a face should be; grin / gape for the scares
        sock_a = 110 if e not in ('smile', 'scream') else 150
        for sx in (-1, 1):
            for k in range(7):
                ell(256 + sx * 70, 236, 50 - k * 5, 44 - k * 4, fill=(30, 26, 36, int(sock_a * (0.25 + 0.75 * k / 6))))
        if e == 'smile':       # a thin grin that is far too wide, curling up toward the ears
            g_ = lambda x: 336 - 110 * (abs(x) / 200.0) ** 5
            d.line([P(256 + x, g_(x)) for x in range(-200, 201, 5)], fill=(12, 8, 12, 255), width=W(8), joint='curve')
            for x in range(-168, 169, 24):          # stitched teeth marks
                d.line([P(256 + x, g_(x) - 13), P(256 + x, g_(x) + 13)], fill=(12, 8, 12, 255), width=W(5))
        elif e == 'scream':    # black holes for eyes, a long gaping mouth
            for sx in (-1, 1):
                ell(256 + sx * 72, 232, 44, 54, fill=(6, 4, 6, 255))
            for k in range(6):
                ell(256, 384, 74 - k * 5, 112 - k * 8, fill=(6, 4, 6, 110 + k * 29))
        return
    rx, ry, px, py, ps = E
    ey = 236
    for sx in (-1, 1):
        cx = 256 + sx * 66
        rxe, rye = rx, ry
        if e == 'confused' and sx == 1:
            rye = ry * 0.62                              # one eye squints
        if rye == 0:
            up = e in ('happy', 'relief')
            box = [P(cx - rx, ey - 22), P(cx + rx, ey + 22)]
            d.arc(box, 200 if up else 20, 340 if up else 160, fill=ink, width=W(10))
            if 'lashes' in extra and not up:
                for k in (-1, 0, 1):
                    d.line([P(cx + k * 14 + sx * 6, ey + 16), P(cx + k * 18 + sx * 10, ey + 30)], fill=ink, width=W(4))
            continue
        if style == 'classic':
            ell(cx + px * 0.4, ey + py * 0.4, rxe * 0.62, rye * 0.8, fill=ink)
            ell(cx + px * 0.4 - rxe * 0.18, ey + py * 0.4 - rye * 0.32, rxe * 0.2, rye * 0.18, fill=(255, 255, 255, 255))
            continue
        if style == 'game':
            # v4 GAME decal (owner brief 2026-12-30: classic blocky-avatar face, not anime): thick ink rim,
            # flat white sclera, one big black pupil, one hard catchlight. No iris colour, no lid shading, no blush.
            ell(cx, ey, rxe + 11, rye + 11, fill=ink)
            ell(cx, ey, rxe, rye, fill=(255, 255, 255, 255))
            pr = min(rxe, rye) * 0.66 * ((0.55 + 0.45 * ps) if e in FEAR else 1.0)
            ell(cx + px, ey + py + 4, pr, pr * 1.12, fill=ink)
            ell(cx + px - pr * 0.32, ey + py + 4 - pr * 0.4, pr * 0.3, pr * 0.3, fill=(255, 255, 255, 255))
            if e in ('suspicious', 'angry') or (e == 'uneasy'):
                lid = rye * (0.5 if e == 'suspicious' else (0.32 if e == 'angry' else 0.42))
                d.rectangle([P(cx - rxe - 12, ey - rye - 14), P(cx + rxe + 12, ey - rye + lid)], fill=(0, 0, 0, 0))
                d.line([P(cx - rxe - 9, ey - rye + lid), P(cx + rxe + 9, ey - rye + lid)], fill=ink, width=W(12))
            if 'lashes' in extra:
                d.line([P(cx + sx * rxe * 0.55, ey - rye * 0.8), P(cx + sx * (rxe * 0.55 + 20), ey - rye - 18)], fill=ink, width=W(9))
            continue
        # expressive HD eye: ink rim, sclera with upper-lid shadow, layered iris, pupil, two catchlights
        ell(cx, ey, rxe + 6, rye + 6, fill=ink)
        ell(cx, ey, rxe, rye, fill=(252, 250, 246, 255))
        d.chord([P(cx - rxe, ey - rye), P(cx + rxe, ey + rye)], 200, 340, fill=(205, 200, 214, 255))      # lid shadow
        ell(cx, ey + rye * 0.12, rxe * 0.97, rye * 0.86, fill=(252, 250, 246, 255))
        ir = min(rxe, rye) * 0.8 * ((0.62 + 0.38 * ps) if e in FEAR else 1.0)     # fear: the iris shrinks, white shows all round
        icx, icy = cx + px, ey + py + 3
        dark = tuple(int(c * 0.55) for c in iris); lite = tuple(min(255, int(c * 1.35 + 30)) for c in iris)
        ell(icx, icy, ir, ir * 1.08, fill=dark + (255,))
        ell(icx, icy, ir * 0.86, ir * 0.94, fill=iris + (255,))
        d.chord([P(icx - ir * 0.8, icy - ir * 0.2), P(icx + ir * 0.8, icy + ir * 0.95)], 20, 160, fill=lite + (255,))   # lower iris glow
        for k in range(10):                                                                                         # iris fibres
            a = k * math.pi / 5
            d.line([P(icx + math.cos(a) * ir * 0.45 * ps, icy + math.sin(a) * ir * 0.48 * ps),
                    P(icx + math.cos(a) * ir * 0.8, icy + math.sin(a) * ir * 0.86)], fill=dark + (150,), width=W(2))
        ell(icx, icy, ir * 0.5 * ps, ir * 0.54 * ps, fill=(8, 8, 10, 255))
        ell(icx - ir * 0.36, icy - ir * 0.34, ir * 0.27, ir * 0.27, fill=(255, 255, 255, 255))
        ell(icx + ir * 0.32, icy + ir * 0.36, ir * 0.11, ir * 0.11, fill=(255, 255, 255, 230))
        if rye > 0 and e not in FEAR:                                                                                  # upper lid line
            d.arc([P(cx - rxe - 6, ey - rye - 6), P(cx + rxe + 6, ey + rye + 6)], 195, 345, fill=ink, width=W(9))
        if e in FEAR:                                                                                                 # fear: lower lid bags + stress lines
            d.arc([P(cx - rxe, ey + rye * 0.6), P(cx + rxe, ey + rye + 22)], 20, 160, fill=(150, 90, 100, 140), width=W(4))
        d.line([P(cx + sx * rxe * 0.7, ey - rye * 0.75), P(cx + sx * (rxe + 12), ey - rye - 6)], fill=ink, width=W(6))
        if e in ('suspicious', 'angry') or (e == 'uneasy'):
            lid = rye * (0.5 if e == 'suspicious' else (0.32 if e == 'angry' else 0.42))
            d.rectangle([P(cx - rxe - 9, ey - rye - 12), P(cx + rxe + 9, ey - rye + lid)], fill=(0, 0, 0, 0))
            d.line([P(cx - rxe - 6, ey - rye + lid), P(cx + rxe + 6, ey - rye + lid)], fill=ink, width=W(7))
        if 'lashes' in extra:
            for k in (0, 1):
                d.line([P(cx + sx * (rxe * 0.5 + k * 8), ey - rye * 0.85 + k * 6), P(cx + sx * (rxe * 0.5 + 14 + k * 8), ey - rye - 12 + k * 6)], fill=ink, width=W(5))
    # brows
    B = BROW[e]
    if len(B) == 2:
        B = B + B
    by = ey - (ry or 40) - 26
    for i, sx in enumerate((-1, 1)):
        cx = 256 + sx * 66
        bi, bo = B[i * 2], B[i * 2 + 1]
        a = P(cx - sx * 34, by + bi); b = P(cx + sx * 36, by + bo)
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - W(5))
        d.line([a, mid, b], fill=brow_c + (255,), width=W(18 if style == 'game' else 13 if style == 'classic' else 12), joint='curve')
        for p_ in (a, b):
            d.ellipse([p_[0] - W(6), p_[1] - W(6), p_[0] + W(6), p_[1] + W(6)], fill=brow_c + (255,))
    if e in ('horrified', 'panic', 'scream', 'terrified'):           # forehead stress creases
        for k in range(2):
            d.arc([P(214, 112 + k * 15), P(298, 140 + k * 15)], 200, 340, fill=(140, 85, 70, 110), width=W(4))
    if style == 'game':
        pass                                                       # game decals: no blush, no cheek tint
    elif style != 'classic' or e in ('happy', 'smile', 'scared', 'terrified', 'shock'):
        if e not in FEAR:                                              # blood drains: no blush when afraid
            ell(256 - 118, 306, 26, 13, fill=blush); ell(256 + 118, 306, 26, 13, fill=blush)
        else:
            ell(256 - 118, 300, 30, 16, fill=(150, 160, 200, 70)); ell(256 + 118, 300, 30, 16, fill=(150, 160, 200, 70))
    if 'glasses' in extra:
        for sx in (-1, 1):
            cx = 256 + sx * 66
            d.ellipse([P(cx - 50, ey - 46), P(cx + 50, ey + 46)], outline=(40, 30, 24, 255), width=W(7))
            d.arc([P(cx - 42, ey - 40), P(cx - 10, ey - 8)], 190, 260, fill=(255, 255, 255, 170), width=W(4))
        d.line([P(256 - 16, ey - 10), P(256 + 16, ey - 10)], fill=(40, 30, 24, 255), width=W(7))
    if 'stubble' in extra:
        d.chord([P(150, 280), P(362, 470)], 0, 180, fill=(60, 40, 30, 42))
    if 'wrinkles' in extra:
        for k in range(2):
            d.arc([P(196, 150 + k * 14), P(316, 190 + k * 14)], 200, 340, fill=(120, 80, 60, 120), width=W(4))
    # mouth
    my = 340
    mo = (96, 22, 34, 255); tongue = (214, 96, 108, 255); teeth = (250, 248, 244, 255)
    if e in ('neutral', 'look_l', 'look_r', 'suspicious', 'blink'):
        d.arc([P(226, my - 18), P(286, my + 8)], 30, 150, fill=ink, width=W(7)) if e != 'suspicious' else d.line([P(232, my), P(282, my - 6)], fill=ink, width=W(7))
    elif e in ('smile', 'relief'):
        d.arc([P(210, my - 34), P(302, my + 14)], 20, 160, fill=ink, width=W(8))
    elif e == 'happy':
        d.chord([P(214, my - 26), P(298, my + 34)], 0, 180, fill=mo, outline=ink, width=W(6))
        d.rectangle([P(226, my + 2), P(286, my + 10)], fill=teeth)
        d.chord([P(232, my + 12), P(280, my + 32)], 0, 180, fill=tongue)
    elif e in ('worried', 'sad'):
        d.arc([P(226, my - 4), P(286, my + 26)], 200, 340, fill=ink, width=W(7))
    elif e == 'angry':
        d.line([P(222, my + 6), P(290, my + 2)], fill=ink, width=W(8))
    elif e in ('scared', 'talk_o', 'gasp'):
        r_ = 16 if e != 'gasp' else 20
        ell(256, my + 4, r_, r_ * 1.25, fill=mo, outline=ink, width=W(6))
        ell(256, my + 4 + r_ * 0.6, r_ * 0.55, r_ * 0.35, fill=tongue)
    elif e == 'talk_a':
        d.chord([P(228, my - 12), P(284, my + 26)], 0, 180, fill=mo, outline=ink, width=W(6))
        d.rectangle([P(238, my - 6), P(274, my + 1)], fill=teeth)
    elif e in ('shock', 'terrified', 'scream', 'panic'):
        rx_, ry_ = dict(shock=(28, 36), terrified=(32, 44), scream=(40, 60), panic=(40, 40))[e]
        cy_ = my + 16
        if e == 'shock':
            ell(256, cy_, rx_, ry_, fill=mo, outline=ink, width=W(6))
            ell(256, cy_ + ry_ * 0.55, rx_ * 0.55, ry_ * 0.28, fill=tongue)
        else:   # fear: a tall open mouth with the corners pulled DOWN (no teeth band, it reads as a grin)
            top_, bot_ = cy_ - ry_ * 0.55, cy_ + ry_
            pts = [P(256 + rx_ * math.cos(a) * (0.62 + 0.38 * math.sin(a)), (top_ + bot_) / 2 + (bot_ - top_) / 2 * math.sin(a))
                   for a in [math.pi + k * 2 * math.pi / 40 for k in range(41)]]
            d.polygon(pts, fill=mo)
            d.line(pts, fill=ink, width=W(6), joint='curve')
            ell(256, bot_ - ry_ * 0.32, rx_ * 0.42, ry_ * 0.2, fill=tongue)
            if e == 'panic':
                d.chord([P(256 - rx_ * 0.55, top_ - 2), P(256 + rx_ * 0.55, top_ + 18)], 0, 180, fill=teeth)
    elif e == 'horrified':   # stretched grimace, gritted teeth
        d.rounded_rectangle([P(210, my - 6), P(302, my + 26)], radius=W(12), fill=teeth, outline=ink, width=W(6))
        for k in range(1, 6):
            x = 210 + k * 92 / 6
            d.line([P(x, my - 3), P(x, my + 23)], fill=(150, 140, 140, 255), width=W(2))
        d.line([P(214, my + 10), P(298, my + 10)], fill=(150, 140, 140, 255), width=W(2))
    elif e == 'confused':
        pts = [P(222 + k * 6, my + 4 + 6 * math.sin(k * 1.1)) for k in range(12)]
        d.line(pts, fill=ink, width=W(7), joint='curve')
    elif e == 'cry':
        d.chord([P(222, my - 4), P(290, my + 36)], 180, 360, fill=mo, outline=ink, width=W(6))
    elif e == 'dread':
        d.line([P(236, my + 6), P(276, my + 6)], fill=ink, width=W(7))
        d.line([P(236, my + 6), P(230, my + 12)], fill=ink, width=W(6))
    elif e == 'uneasy':
        d.arc([P(230, my - 2), P(282, my + 18)], 200, 330, fill=ink, width=W(7))
    # liquids: sweat (fear) and tears (cry)
    sweat = (150, 205, 245, 235)
    if e in ('terrified', 'panic', 'horrified', 'dread', 'scream'):
        for sx, yy in ((1, 150), (-1, 175)) if e != 'dread' else ((1, 150),):
            x = 256 + sx * 100
            d.polygon([P(x, yy - 18), P(x - 9, yy + 4), P(x + 9, yy + 4)], fill=sweat)
            ell(x, yy + 6, 9, 10, fill=sweat)
            ell(x - 3, yy + 2, 3, 3, fill=(255, 255, 255, 230))
    if e == 'cry':
        for sx in (-1, 1):
            cx = 256 + sx * 66
            d.line([P(cx + sx * 14, ey + 44), P(cx + sx * 20, ey + 90), P(cx + sx * 16, ey + 130)], fill=sweat, width=W(11), joint='curve')
            ell(cx + sx * 16, ey + 134, 10, 12, fill=sweat)

def face_atlas(char, style, iris=(70, 120, 200), brow=(70, 42, 26), extra=()):
    C = 512 * FS
    im = Image.new('RGBA', (C * GRID, C * GRID), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, e in enumerate(EXPR):
        face_cell(d, (i % GRID) * C, (i // GRID) * C, e, style, iris, brow, extra=extra)
    im.resize((ATLAS, ATLAS), Image.LANCZOS).save(f'{OUT}/{char}_face_{style}.png')

CHARS = {
    # narrator: navy-blue hoodie with the Boo print, jeans, white sneakers with a red stripe
    'kid': lambda: (hoodie('kid', (52, 88, 176)), jeans('kid'), face_atlas('kid', 'classic', extra=('lashes',)), face_atlas('kid', 'expressive', extra=('lashes',))),
    'mom': lambda: (top_generic('mom', 'cardigan', (64, 120, 92), (236, 196, 160), under=(238, 228, 206)), trousers('mom', (52, 48, 70), shoe=(120, 50, 40)),
                    face_atlas('mom', 'expressive', iris=(90, 130, 80), brow=(96, 50, 24), extra=('lashes',))),
    'dad': lambda: (top_generic('dad', 'flannel', (170, 40, 36), (226, 196, 172), c2=(40, 30, 36), tee=(52, 52, 58)), jeans('dad', (54, 74, 108), shoe=(110, 74, 44), stripe=(90, 60, 36), sole=(60, 44, 30)),
                    face_atlas('dad', 'expressive', iris=(110, 80, 50), brow=(40, 26, 16), extra=('stubble',))),
    'pell': lambda: (top_generic('pell', 'vest', (110, 64, 34), (230, 200, 176), shirt=(236, 232, 222), tie=(170, 30, 40)), trousers('pell', (88, 84, 80), shoe=(50, 30, 20)),
                     face_atlas('pell', 'expressive', iris=(90, 110, 120), brow=(200, 200, 204), extra=('glasses', 'wrinkles'))),
    'guest': lambda: (top_generic('guest', 'suit', (22, 22, 28), (214, 214, 220), shirt=(200, 200, 206), tie=(14, 14, 18)), trousers('guest', (20, 20, 26), shoe=(12, 12, 14), sole=(8, 8, 8)),
                      face_atlas('guest', 'expressive', extra=('guest',))),
}

# extras (EP01 background cast): textures only; hair/skin/face come from r6.Avatar overrides
_SCHOOL = [(153, 26, 26), (26, 115, 51), (217, 153, 26), (102, 38, 128), (26, 102, 153), (179, 77, 26)]
CHARS.update({
    'nbr':    lambda: (top_generic('nbr', 'cardigan', (150, 80, 34), (236, 196, 160), under=(232, 222, 200)), trousers('nbr', (60, 52, 46), shoe=(70, 40, 30))),
    'girl87': lambda: (hoodie('girl87', (20, 56, 150), logo=False), jeans('girl87', (80, 100, 140), shoe=(236, 236, 230), stripe=(30, 60, 150))),
    'mom87':  lambda: (top_generic('mom87', 'cardigan', (110, 56, 96), (236, 196, 160), under=(236, 226, 210)), trousers('mom87', (70, 60, 80), shoe=(90, 40, 40))),
    'dad87':  lambda: (top_generic('dad87', 'flannel', (52, 70, 120), (226, 196, 172), c2=(200, 200, 210), tee=(220, 220, 224)), jeans('dad87', (60, 80, 116), shoe=(110, 74, 44), stripe=(90, 60, 36), sole=(60, 44, 30))),
    'bride':  lambda: (top_generic('bride', 'cardigan', (244, 242, 236), (236, 196, 160), under=(252, 250, 246)), trousers('bride', (244, 242, 236), shoe=(236, 230, 222), crease=False)),
    'groom':  lambda: (top_generic('groom', 'suit', (24, 24, 30), (226, 196, 172), shirt=(240, 240, 240), tie=(130, 20, 30)), trousers('groom', (24, 24, 30), shoe=(14, 14, 16))),
    'fa':     lambda: (top_generic('fa', 'flannel', (40, 90, 70), (226, 196, 172), c2=(30, 40, 36), tee=(220, 220, 220)), jeans('fa', (54, 74, 108), shoe=(110, 74, 44), stripe=(90, 60, 36), sole=(60, 44, 30))),
    'fm':     lambda: (top_generic('fm', 'cardigan', (160, 40, 80), (236, 196, 160), under=(240, 232, 214)), trousers('fm', (50, 50, 70), shoe=(110, 40, 40))),
    'fk':     lambda: (hoodie('fk', (230, 140, 28), logo=False), jeans('fk')),
})
for _i, _c in enumerate(_SCHOOL):
    CHARS['s%d' % _i] = (lambda c, n: lambda: (hoodie(n, c, logo=False), jeans(n)))(_c, 's%d' % _i)

def game_faces(chars=('kid', 'dad', 'mom', 'pell')):
    """v4 game-look decal atlases: <char>_face_game.png (ink-dark brows)"""
    ex = {'kid': ('lashes',), 'mom': ('lashes',), 'pell': ('glasses', 'wrinkles'), 'dad': ('stubble',)}
    for c in chars:
        face_atlas(c, 'game', brow=(34, 24, 18), extra=ex.get(c, ()))

if __name__ == '__main__':
    L_ = {k: {'regions': v[0], 'size': v[1]} for k, v in BOX().items()}; L_['_face'] = {'grid': GRID, 'expr': EXPR}
    json.dump(L_, open(f'{OUT}/layout.json', 'w'), indent=1)
    if sys.argv[1:2] == ['--game']:
        game_faces(tuple(sys.argv[2:]) or ('kid', 'dad', 'mom', 'pell')); sys.exit(0)
    for c in (sys.argv[1:] or CHARS):
        CHARS[c](); print('tex', c)
