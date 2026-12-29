"""Ghostmode R6-style avatar textures (system python3 + PIL). ORIGINAL art, painted procedurally.
Writes assets/r6/<char>_<part>.png (box UV layout, see BOX) and <char>_face_<style>.png (4x4 expression atlas).
python3 r6_tex.py [char ...]"""
from PIL import Image, ImageDraw, ImageFilter
import json, math, os, random, sys
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'r6')
os.makedirs(OUT, exist_ok=True)
PX = 384                 # pixels per stud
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
    rnd = random.Random(seed)
    px = im.load(); W, H = im.size
    n = Image.effect_noise((W // 2, H // 2), 40).resize((W, H)).filter(ImageFilter.GaussianBlur(1))
    nl = n.load()
    for y in range(0, H):
        for x in range(0, W):
            r, g, b, a = px[x, y]
            k = (nl[x, y] - 128) / 128 * amt
            px[x, y] = (max(0, min(255, int(r + k))), max(0, min(255, int(g + k))), max(0, min(255, int(b + k))), a)
    return im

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
    def save(self, path, amt=5, seed=1):
        im = self.im.resize((self.im.width // SS, self.im.height // SS), Image.LANCZOS)
        noise_over(im, amt, seed).save(path)

SIDES = ('front', 'back', 'left', 'right')

# ------------------------------------------------------------------ garments
def hoodie(char, col, string=(240, 240, 236), logo=True, hand=(245, 205, 160)):
    t = Painter('torso')
    for s in SIDES + ('top', 'bottom'):
        t.fill(s, col, grad=0.16 if s in SIDES else 0)
    for s in SIDES:
        t.ribs(s, 0.88, 1.0, shade(col, 0.9), n=18 if s in ('front', 'back') else 9)
    # hood opening + drawstrings (front)
    t.poly('front', [(0.22, 0), (0.5, 0.2), (0.78, 0), (0.68, 0), (0.5, 0.12), (0.32, 0)], shade(col, 0.62))
    t.line('front', [(0.22, 0), (0.5, 0.2), (0.78, 0)], shade(col, 1.18), 5)
    for u, L in ((0.42, 0.42), (0.58, 0.36)):
        t.line('front', [(u, 0.13), (u - 0.01, L)], string, 7)
        t.rect('front', u - 0.018, L, u + 0.008, L + 0.05, (200, 200, 196))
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
    t.save(f'{OUT}/{char}_torso.png', 5, 2)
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
    a.save(f'{OUT}/{char}_arm.png', 4, 3)

def jeans(char, col=(66, 92, 138), shoe=(244, 244, 240), stripe=(214, 52, 52), sole=(120, 120, 124)):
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
    l.save(f'{OUT}/{char}_leg.png', 6, 4)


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
    x, y, w, h = p.reg(s)
    for k in range(n * 2):
        u = k / (n * 2)
        p.rect(s, u, 0, u + 0.5 / (n * 2) * 1.2, 1, c2 + (90,) if len(c2) == 3 else c2)
    for k in range(n * 2):
        v = k / (n * 2)
        p.rect(s, 0, v, 1, v + 0.5 / (n * 2) * 1.2, shade(c2, 0.9)[:3] + (90,))
    for k in range(n * 2):
        u = (k + 0.5) / (n * 2)
        p.line(s, [(u, 0), (u, 1)], (240, 220, 200), 1)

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
    t.save(f'{OUT}/{char}_torso.png', 5, 2)
    a.save(f'{OUT}/{char}_arm.png', 4, 3)

def trousers(char, col, shoe=(60, 40, 28), sole=(30, 26, 24), crease=True):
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
    l.save(f'{OUT}/{char}_leg.png', 5, 4)

# ------------------------------------------------------------------ faces (decal style, original)
EXPR = ['neutral', 'smile', 'happy', 'worried', 'scared', 'shock', 'sad', 'angry',
        'suspicious', 'blink', 'talk_a', 'talk_o', 'look_l', 'look_r', 'terrified', 'relief']

def face_cell(d, ox, oy, e, style, iris, brow_c, ink=(28, 22, 24, 255), blush=(240, 130, 140, 120), extra=()):
    S = SS * 2
    def P(x, y): return (ox + x * S, oy + y * S)
    def ell(cx, cy, rx, ry, **kw): d.ellipse([P(cx - rx, cy - ry), P(cx + rx, cy + ry)], **kw)
    # eye params: rx, ry, pupil dx, dy, pupil scale
    E = dict(neutral=(30, 44, 0, 0, 1), smile=(30, 40, 0, 0, 1), happy=(30, 0, 0, 0, 1), worried=(32, 46, 0, 4, 0.95),
             scared=(36, 52, 0, 0, 0.7), shock=(40, 58, 0, 0, 0.5), sad=(30, 38, 0, 6, 1), angry=(30, 32, 0, 0, 0.9),
             suspicious=(30, 20, 6, 0, 1), blink=(30, 0, 0, 0, 1), talk_a=(30, 44, 0, 0, 1), talk_o=(32, 46, 0, 0, 0.9),
             look_l=(30, 44, -10, 0, 1), look_r=(30, 44, 10, 0, 1), terrified=(40, 60, 0, 6, 0.45), relief=(30, 0, 0, 0, 1))[e]
    rx, ry, px, py, ps = E
    ey = 236
    for sx in (-1, 1):
        cx = 256 + sx * 66
        if ry == 0:
            up = e in ('happy', 'relief')
            box = [P(cx - rx, ey - 22), P(cx + rx, ey + 22)]
            d.arc(box, 200 if up else 20, 340 if up else 160, fill=ink, width=10 * S)
            continue
        if style == 'classic':                         # solid ink ovals + catchlight
            ell(cx + px * 0.4, ey + py * 0.4, rx * 0.62, ry * 0.8, fill=ink)
            ell(cx + px * 0.4 - rx * 0.18, ey + py * 0.4 - ry * 0.32, rx * 0.2, ry * 0.18, fill=(255, 255, 255, 255))
        else:                                          # expressive: sclera, iris, pupil, lashes
            ell(cx, ey, rx + 5, ry + 5, fill=ink)
            ell(cx, ey, rx, ry, fill=(252, 250, 246, 255))
            ir = min(rx, ry) * 0.78
            ell(cx + px, ey + py + 3, ir, ir * 1.08, fill=iris + (255,))
            ell(cx + px, ey + py + 3, ir * 0.5 * ps, ir * 0.54 * ps, fill=(10, 10, 12, 255))
            ell(cx + px - ir * 0.35, ey + py - ir * 0.3, ir * 0.26, ir * 0.26, fill=(255, 255, 255, 255))
            ell(cx + px + ir * 0.3, ey + py + ir * 0.35, ir * 0.11, ir * 0.11, fill=(255, 255, 255, 230))
            d.line([P(cx + sx * rx * 0.7, ey - ry * 0.75), P(cx + sx * (rx + 12), ey - ry - 6)], fill=ink, width=6 * S)
        if e in ('suspicious', 'angry'):
            lid = ry * (0.5 if e == 'suspicious' else 0.32)
            d.rectangle([P(cx - rx - 8, ey - ry - 10), P(cx + rx + 8, ey - ry + lid)], fill=(0, 0, 0, 0))
            d.line([P(cx - rx - 6, ey - ry + lid), P(cx + rx + 6, ey - ry + lid)], fill=ink, width=7 * S)
    # brows: (inner dy, outer dy) relative to eye top
    B = dict(neutral=(0, 0), smile=(-2, -2), happy=(-4, -4), worried=(-14, 8), scared=(-18, 6), shock=(-22, -14),
             sad=(-12, 10), angry=(14, -10), suspicious=(8, -6), blink=(0, 0), talk_a=(-2, -2), talk_o=(-6, -4),
             look_l=(0, 0), look_r=(0, 0), terrified=(-20, 10), relief=(-6, -2))[e]
    by = ey - (E[1] or 40) - 26
    for sx in (-1, 1):
        cx = 256 + sx * 66
        a = P(cx - sx * 34, by + B[0]); b = P(cx + sx * 36, by + B[1])
        d.line([a, b], fill=brow_c + (255,), width=(13 if style == 'classic' else 11) * S)
        for p in (a, b):
            d.ellipse([p[0] - 6 * S, p[1] - 6 * S, p[0] + 6 * S, p[1] + 6 * S], fill=brow_c + (255,))
    if style != 'classic' or e in ('happy', 'smile', 'scared', 'terrified', 'shock'):
        ell(256 - 118, 306, 26, 13, fill=blush); ell(256 + 118, 306, 26, 13, fill=blush)
    if 'glasses' in extra:
        for sx in (-1, 1):
            cx = 256 + sx * 66
            d.ellipse([P(cx - 50, ey - 46), P(cx + 50, ey + 46)], outline=(40, 30, 24, 255), width=7 * S)
        d.line([P(256 - 16, ey - 10), P(256 + 16, ey - 10)], fill=(40, 30, 24, 255), width=7 * S)
    if 'stubble' in extra:
        d.chord([P(150, 280), P(362, 470)], 0, 180, fill=(60, 40, 30, 70))
    if 'lashes' in extra and E[1]:
        for sx in (-1, 1):
            cx = 256 + sx * 66
            for k in (0, 1):
                d.line([P(cx + sx * (E[0] * 0.5 + k * 8), ey - E[1] * 0.85 + k * 6), P(cx + sx * (E[0] * 0.5 + 14 + k * 8), ey - E[1] - 12 + k * 6)], fill=ink, width=5 * S)
    if 'wrinkles' in extra:
        for k in range(2):
            d.arc([P(196, 150 + k * 14), P(316, 190 + k * 14)], 200, 340, fill=(120, 80, 60, 120), width=4 * S)
    # mouth
    my = 340
    mo = (110, 30, 40, 255); tongue = (220, 100, 110, 255)
    if e in ('neutral', 'look_l', 'look_r', 'suspicious', 'blink'):
        d.arc([P(226, my - 18), P(286, my + 8)], 30, 150, fill=ink, width=7 * S) if e != 'suspicious' else d.line([P(232, my), P(282, my - 6)], fill=ink, width=7 * S)
    elif e in ('smile', 'relief'):
        d.arc([P(210, my - 34), P(302, my + 14)], 20, 160, fill=ink, width=8 * S)
    elif e == 'happy':
        d.chord([P(214, my - 26), P(298, my + 34)], 0, 180, fill=mo, outline=ink, width=6 * S)
        d.chord([P(232, my + 4), P(280, my + 30)], 0, 180, fill=tongue)
    elif e in ('worried', 'sad'):
        d.arc([P(226, my - 4), P(286, my + 26)], 200, 340, fill=ink, width=7 * S)
    elif e == 'angry':
        d.line([P(222, my + 6), P(290, my + 2)], fill=ink, width=8 * S)
    elif e in ('scared', 'talk_o'):
        ell(256, my + 4, 16, 20, fill=mo, outline=ink, width=6 * S)
    elif e == 'talk_a':
        d.chord([P(228, my - 12), P(284, my + 26)], 0, 180, fill=mo, outline=ink, width=6 * S)
    elif e in ('shock', 'terrified'):
        ell(256, my + 12, 28 if e == 'shock' else 34, 36 if e == 'shock' else 40, fill=mo, outline=ink, width=6 * S)
        ell(256, my + 28, 16, 10, fill=tongue)
    if e == 'terrified':
        d.line([P(352, 150), P(352, 190)], fill=(120, 190, 240, 230), width=8 * S)
        ell(352, 196, 9, 11, fill=(120, 190, 240, 230))

def face_atlas(char, style, iris=(70, 120, 200), brow=(70, 42, 26), extra=()):
    C = 512 * SS * 2
    im = Image.new('RGBA', (C * 4 // (SS * 2) * SS * 2, C * 4 // (SS * 2) * SS * 2), (0, 0, 0, 0))
    im = Image.new('RGBA', (512 * 4 * SS * 2, 512 * 4 * SS * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, e in enumerate(EXPR):
        face_cell(d, (i % 4) * 512 * SS * 2, (i // 4) * 512 * SS * 2, e, style, iris, brow, extra=extra)
    im.resize((2048, 2048), Image.LANCZOS).save(f'{OUT}/{char}_face_{style}.png')

CHARS = {
    # narrator: navy-blue hoodie with the Boo print, jeans, white sneakers with a red stripe
    'kid': lambda: (hoodie('kid', (52, 88, 176)), jeans('kid'), face_atlas('kid', 'classic', extra=('lashes',)), face_atlas('kid', 'expressive', extra=('lashes',))),
    'mom': lambda: (top_generic('mom', 'cardigan', (64, 120, 92), (236, 196, 160), under=(238, 228, 206)), trousers('mom', (52, 48, 70), shoe=(120, 50, 40)),
                    face_atlas('mom', 'expressive', iris=(90, 130, 80), brow=(96, 50, 24), extra=('lashes',))),
    'dad': lambda: (top_generic('dad', 'flannel', (170, 40, 36), (226, 196, 172), c2=(40, 30, 36), tee=(52, 52, 58)), jeans('dad', (54, 74, 108), shoe=(110, 74, 44), stripe=(90, 60, 36), sole=(60, 44, 30)),
                    face_atlas('dad', 'expressive', iris=(110, 80, 50), brow=(40, 26, 16), extra=('stubble',))),
    'pell': lambda: (top_generic('pell', 'vest', (110, 64, 34), (230, 200, 176), shirt=(236, 232, 222), tie=(170, 30, 40)), trousers('pell', (88, 84, 80), shoe=(50, 30, 20)),
                     face_atlas('pell', 'expressive', iris=(90, 110, 120), brow=(200, 200, 204), extra=('glasses', 'wrinkles'))),
    'guest': lambda: (top_generic('guest', 'suit', (22, 22, 28), (214, 214, 220), shirt=(200, 200, 206), tie=(14, 14, 18)), trousers('guest', (20, 20, 26), shoe=(12, 12, 14), sole=(8, 8, 8))),
}

if __name__ == '__main__':
    json.dump({k: {'regions': v[0], 'size': v[1]} for k, v in BOX().items()}, open(f'{OUT}/layout.json', 'w'), indent=1)
    for c in (sys.argv[1:] or CHARS):
        CHARS[c](); print('tex', c)
