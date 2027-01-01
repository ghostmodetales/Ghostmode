"""Original GhostModeTales clothing + classic-style face decals for the SoftGB Blocky R6 rig.

The SoftGB rig (personal + commercial use, NO redistribution) is NOT in this repo. This script only reads a geometry
dump of it (uvw.json from dump_uv.py: rest-pose world coords + 'Faceless' UVs) and paints OUR OWN art into that layout:
each body face is drawn as a flat 2D tile (classic shirt/pants look), then baked into the rig's UV atlas by 3D position.

  python3 paint.py <uvw.json> <outdir> [char ...]     -> <outdir>/<char>_body.png (2048) + <char>_face_<expr>.png (2000)

Rig space: faces +Y, right arm at +X, legs z 0-2, torso z 2-4 (x -1..1, y -0.5..0.5), arms x +-1..2, head z 3.9-5.1.
"""
import sys, os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PX = 256                     # tile pixels per stud
ATLAS = 2048


def rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


# ------------------------------------------------------------------ characters (original designs)
CAST = {
    # narrator: the GhostModeTales hoodie (royal blue, white cords, kangaroo pocket, small Boo print), jeans, white sneakers
    'kid': dict(skin='#E8B48C', top='hoodie', top_c='#2F62C8', trim='#F2F2F2', pants='jeans', pants_c='#3B5D8F',
                shoe='#F4F4F4', stripe='#D23A3A', face=dict(lash=True, brow='#4A2A18', mouth='#3A1A14'), print_boo=True),
    # mom: sage cardigan over a cream tee, charcoal trousers, brown flats
    'mom': dict(skin='#D9A27A', top='cardigan', top_c='#D9606C', pat=('dots', '#F6E7D0'), trim='#EFE6D2', pants='trousers', pants_c='#3A3846',
                shoe='#6E3A28', stripe=None, face=dict(lash=True, brow='#3A2014', mouth='#4A1A16', lips='#B0504A')),
    # Mr. Pell, the photo-shop owner: white shirt, brown waistcoat, red tie, grey trousers, dark shoes, glasses
    'pell': dict(skin='#E2B496', top='vest', top_c='#7A4A2A', trim='#F2EFE8', tie='#B02A30', sleeve_pat=('gingham', '#7FA6D8'), pants='trousers', pants_c='#6E6C6A',
                 shoe='#2A1C14', stripe=None, face=dict(glasses=True, brow='#8A8A8A', mouth='#3A1A14', stache='#9A9A9A')),
    # v6 (2026-12-31): Theo, Lily's little brother (6): dinosaur-green hoodie with yellow dots
    'theo': dict(skin='#E8B48C', top='hoodie', top_c='#3FA34D', pat=('dots', '#F7D84A'), trim='#F2F2F2', pants='jeans', pants_c='#2F4F80',
                 shoe='#E23B3B', stripe='#F2F2F2', face=dict(lash=False, brow='#5A3218', mouth='#3A1A14')),
    # background residents: bold, readable outfits
    'rman': dict(skin='#B9805A', top='hoodie', top_c='#E0A21C', trim='#3A2A1A', pants='jeans', pants_c='#2E3440',
                 shoe='#1E1E1E', stripe=None, face=dict(lash=False, brow='#1A1410', mouth='#2A1410')),
    'rwoman': dict(skin='#F0C8A6', top='cardigan', top_c='#7A5BC7', pat=('hearts', '#F4B8D8'), trim='#FFFFFF', pants='trousers', pants_c='#1F2A44',
                   shoe='#C23A6A', stripe=None, face=dict(lash=True, brow='#6A4020', mouth='#4A1A16', lips='#C0506A')),
    'rboy': dict(skin='#8A5A3A', top='hoodie', top_c='#D8343A', pat=('dots', '#FFFFFF'), trim='#FFFFFF', pants='jeans', pants_c='#3B5D8F',
                 shoe='#F4F4F4', stripe='#2F62C8', face=dict(lash=False, brow='#1A1008', mouth='#2A1008')),
    'rgirl': dict(skin='#F2C9A8', top='hoodie', top_c='#F2C230', pat=('hearts', '#F26A8A'), trim='#FFFFFF', pants='jeans', pants_c='#5B3F8F',
                  shoe='#FFFFFF', stripe='#F26A8A', face=dict(lash=True, brow='#2A1A10', mouth='#4A1A16')),
    'rgran': dict(skin='#E8BFA0', top='cardigan', top_c='#9C7BD0', pat=('dots', '#FFFFFF'), trim='#F4EBDD', pants='trousers', pants_c='#4A4A56',
                  shoe='#3A2A20', stripe=None, face=dict(lash=True, glasses=True, brow='#B0B0B0', mouth='#4A1A16', lips='#B05A60')),
    # v9 the Guest (EP01): a too-tall pale man in a black suit, white shirt, thin dark-red tie (original design)
    'guest': dict(skin='#D6D2CA', top='vest', top_c='#14141A', trim='#ECE8E0', tie='#5A0F14', sleeve='#17171E', sleeve_pat=None, pants='trousers', pants_c='#101014',
                  shoe='#0A0A0C', stripe=None, face=dict(lash=False, brow='#1A1A1A', mouth='#2A1010')),
    # Dad: only ever seen from behind or as a tall shape - his old brown jacket over a grey tee
    'dad': dict(skin='#D9A27A', top='cardigan', top_c='#6A4428', trim='#8A8F96', pants='jeans', pants_c='#2E3A52',
                shoe='#2A1C14', stripe=None, face=dict(lash=False, brow='#2A1810', mouth='#2A1410', stache='#3A2416')),
}


# ------------------------------------------------------------------ tiles: one flat image per body face
def tile(w, h, col):
    return Image.new('RGB', (max(1, int(w * PX)), max(1, int(h * PX))), col)


def ptile(w, h, col, pat=None):
    """v6 (owner brief 2026-12-31): a colour tile with a bold game-clothing print, so outfits read at phone size.
    pat = (kind, colour): 'dots' polka dots, 'gingham' 2-tone check, 'hearts' small hearts."""
    t = tile(w, h, col)
    if not pat:
        return t
    kind, pc = pat; pc = rgb(pc); d = ImageDraw.Draw(t); W, H = t.size
    if kind == 'dots':
        st = int(0.34 * PX); r = int(0.06 * PX)
        for j, y in enumerate(range(st // 2, H + st, st)):
            for x in range(st // 2 + (st // 2 if j % 2 else 0), W + st, st):
                d.ellipse([x - r, y - r, x + r, y + r], fill=pc)
    elif kind == 'gingham':
        st = int(0.2 * PX); mix = tuple((a + b) // 2 for a, b in zip(col, pc))
        for x in range(0, W, 2 * st):
            d.rectangle([x, 0, x + st - 1, H], fill=mix)
        for y in range(0, H, 2 * st):
            d.rectangle([0, y, W, y + st - 1], fill=mix)
            for x in range(0, W, 2 * st):
                d.rectangle([x, y, x + st - 1, y + st - 1], fill=pc)
    elif kind == 'hearts':
        st = int(0.4 * PX); r = int(0.055 * PX)
        for j, y in enumerate(range(st // 2, H + st, st)):
            for x in range(st // 2 + (st // 2 if j % 2 else 0), W + st, st):
                d.ellipse([x - 2 * r, y - r, x, y + r], fill=pc); d.ellipse([x, y - r, x + 2 * r, y + r], fill=pc)
                d.polygon([(x - 2 * r, y), (x + 2 * r, y), (x, y + 2.3 * r)], fill=pc)
    return t


def soft_noise(im, amt=6, seed=1):
    """very light, even cloth grain (game texture, not photo fabric)"""
    a = np.asarray(im).astype(np.float32)
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (a.shape[0] // 4 + 1, a.shape[1] // 4 + 1)).astype(np.float32)
    n = np.kron(n, np.ones((4, 4), np.float32))[:a.shape[0], :a.shape[1]]
    a += n[..., None] * amt
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def cloth_shade(im, part, face_k, c):
    """fabric material pass (2026-12-31, from the Roblox clothing-template look in the reference frames):
    knit ribs (tops) / denim twill (jeans) / fine weave, soft top-light gradient, darker block edges (template AO),
    and soft folds at the waist, elbows and knees. Skin areas (hands, head) keep their flat colour."""
    if part == 'head' or face_k in ('top', 'bottom'):
        return im
    a = np.asarray(im).astype(np.float32); H, W = a.shape[:2]
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    skin = np.array(rgb(c['skin']), np.float32)
    is_skin = (np.abs(a - skin).sum(2) < 18)
    leg = part.startswith('leg'); top_kind = c['top']
    if leg and c['pants'] == 'jeans':
        tex = 1 + 0.06 * np.sin((x + y) * 2 * math.pi / 7.0)                         # denim twill
    elif leg:
        tex = 1 + 0.025 * np.sin(x * 2 * math.pi / 5.0)
    elif top_kind in ('hoodie', 'cardigan'):
        tex = 1 + 0.045 * np.sin(x * 2 * math.pi / 6.0) * (0.7 + 0.3 * np.sin(y * 2 * math.pi / 9.0))   # knit ribs
    else:
        tex = 1 + 0.025 * np.sin((x - y) * 2 * math.pi / 6.0)
    grad = 1.06 - 0.14 * (y / H)                                                   # light from above
    ex = np.minimum(x, W - 1 - x) / max(1.0, 0.09 * W)
    edge = 0.88 + 0.12 * np.clip(ex, 0, 1)                                          # template edge shading
    fold = np.ones_like(x)
    def crease(cy, amp, width, wav=0.0):
        nonlocal fold
        yy = cy * H + wav * H * np.sin(x / W * math.pi * 2)
        fold -= amp * np.exp(-((y - yy) / (width * H)) ** 2)
    if part == 'torso' and face_k in ('front', 'back'):
        crease(0.80, 0.10, 0.025, 0.02); crease(0.72, 0.06, 0.02, -0.015)
    if part.startswith('arm'):
        crease(0.48, 0.10, 0.03, 0.03); crease(0.53, 0.06, 0.02, -0.02)
    if leg:
        crease(0.42, 0.10, 0.025, 0.03); crease(0.62, 0.06, 0.02, -0.03)
    k = tex * grad * edge * fold
    k = np.where(is_skin, 0.98 + 0.04 * (1 - y / H), k)
    return Image.fromarray(np.clip(a * k[..., None], 0, 255).astype(np.uint8))


def seam(d, pts, col, w=3):
    d.line(pts, fill=col, width=w)


def boo_print(d, cx, cy, s):
    """small Boo chest print: domed white ghost with a wavy hem, nub arms, oval eyes, blush (s = height in px)"""
    w = s * 0.8; ol = (150, 170, 205); wh = (250, 250, 252)
    top, bot = cy - s / 2, cy + s * 0.32
    for col, g in ((ol, 5), (wh, 0)):
        d.ellipse([cx - w / 2 - g, top - g, cx + w / 2 + g, top + w + g], fill=col)
        d.rectangle([cx - w / 2 - g, top + w / 2, cx + w / 2 + g, bot], fill=col)
        for sx in (-1, 1):
            d.ellipse([cx + sx * w * 0.5 - s * 0.1 - g, cy - s * 0.02 - g, cx + sx * w * 0.5 + s * 0.1 + g, cy + s * 0.14 + g], fill=col)
        for k in range(3):
            x0 = cx - w / 2 + k * w / 3
            d.ellipse([x0 - g, bot - w / 6 - g, x0 + w / 3 + g, bot + w / 6 + g], fill=col)
    for sx in (-1, 1):
        ex = cx + sx * w * 0.19
        d.ellipse([ex - s * 0.075, cy - s * 0.2, ex + s * 0.075, cy + s * 0.04], fill=(24, 24, 30))
        d.ellipse([ex - s * 0.045, cy - s * 0.17, ex, cy - s * 0.1], fill=(255, 255, 255))
        d.ellipse([cx + sx * w * 0.33 - s * 0.06, cy + s * 0.05, cx + sx * w * 0.33 + s * 0.06, cy + s * 0.11], fill=(244, 160, 180))


def torso_tiles(c):
    top = rgb(c['top_c']); trim = rgb(c['trim']); dark = shade(top, 0.78)
    T = {}
    f = ptile(2, 2, top, c.get('pat')); d = ImageDraw.Draw(f); W, H = f.size
    if c['top'] == 'hoodie':
        d.rectangle([0, H - 0.18 * PX, W, H], fill=dark)                                     # ribbed waistband
        for x in range(0, W, 10):
            d.line([x, H - 0.18 * PX, x, H], fill=shade(top, 0.7), width=2)
        d.rounded_rectangle([0.42 * PX, H - 0.86 * PX, W - 0.42 * PX, H - 0.24 * PX], radius=18, fill=shade(top, 0.92), outline=dark, width=5)   # kangaroo pocket
        d.line([0.42 * PX, H - 0.62 * PX, 0.42 * PX, H - 0.3 * PX], fill=shade(top, 0.6), width=6)
        d.line([W - 0.42 * PX, H - 0.62 * PX, W - 0.42 * PX, H - 0.3 * PX], fill=shade(top, 0.6), width=6)
        d.polygon([(0.62 * PX, 0), (W - 0.62 * PX, 0), (W / 2, 0.36 * PX)], fill=dark)        # hood neckline V
        d.polygon([(0.7 * PX, 0), (W - 0.7 * PX, 0), (W / 2, 0.26 * PX)], fill=shade(top, 0.55))
        for sx in (-1, 1):                                                                     # drawstrings
            x = W / 2 + sx * 0.2 * PX
            d.line([x, 0.2 * PX, x + sx * 6, 0.82 * PX], fill=trim, width=9)
            d.rounded_rectangle([x + sx * 6 - 7, 0.82 * PX, x + sx * 6 + 7, 0.92 * PX], radius=4, fill=(190, 190, 196))
        if c.get('print_boo'):
            boo_print(d, W / 2 - 0.52 * PX, 0.7 * PX, 0.44 * PX)                               # small print on the wearer's left chest
    elif c['top'] == 'cardigan':
        tee = trim
        d.polygon([(0.64 * PX, 0), (W - 0.64 * PX, 0), (W - 0.74 * PX, H), (0.74 * PX, H)], fill=tee)           # open front
        d.arc([0.7 * PX, -0.3 * PX, W - 0.7 * PX, 0.3 * PX], 0, 180, fill=shade(tee, 0.8), width=6)          # tee neckline
        for sx in (0, 1):
            x0 = 0.64 * PX if sx == 0 else W - 0.74 * PX
            d.rectangle([x0, 0, x0 + 0.1 * PX, H], fill=shade(top, 0.84))                                  # button band
            for k in range(4):
                bx = x0 + 0.05 * PX + (0.04 * PX if sx == 0 else -0.04 * PX)
                if sx == 0:
                    d.ellipse([bx - 9, (0.4 + k * 0.42) * PX - 9, bx + 9, (0.4 + k * 0.42) * PX + 9], fill=(232, 222, 200))
        d.rectangle([0, H - 0.14 * PX, W, H], fill=shade(top, 0.84))
        for x in range(0, W, 9):
            d.line([x, H - 0.14 * PX, x, H], fill=shade(top, 0.74), width=2)
    elif c['top'] == 'vest':
        shirt = trim
        d.rectangle([0, 0, W, H], fill=shirt)
        d.polygon([(0.0, 0.0), (0.6 * PX, 0.0), (W / 2, 1.0 * PX), (W / 2, H), (0, H)], fill=top)            # waistcoat panels
        d.polygon([(W, 0.0), (W - 0.6 * PX, 0.0), (W / 2, 1.0 * PX), (W / 2, H), (W, H)], fill=top)
        d.line([(W / 2, 1.0 * PX), (W / 2, H)], fill=shade(top, 0.6), width=5)
        for k in range(3):
            d.ellipse([W / 2 + 14 - 8, (1.15 + k * 0.26) * PX - 8, W / 2 + 14 + 8, (1.15 + k * 0.26) * PX + 8], fill=(214, 186, 120))
        d.polygon([(W / 2 - 0.1 * PX, 0.1 * PX), (W / 2 + 0.1 * PX, 0.1 * PX), (W / 2 + 0.06 * PX, 0.2 * PX), (W / 2 - 0.06 * PX, 0.2 * PX)], fill=rgb(c['tie']))
        d.polygon([(W / 2 - 0.07 * PX, 0.2 * PX), (W / 2 + 0.07 * PX, 0.2 * PX), (W / 2 + 0.11 * PX, 0.95 * PX), (W / 2, 1.05 * PX), (W / 2 - 0.11 * PX, 0.95 * PX)], fill=rgb(c['tie']))
        d.polygon([(0.62 * PX, 0), (W / 2 - 0.1 * PX, 0.1 * PX), (W / 2 - 0.2 * PX, 0.2 * PX)], fill=shade(shirt, 0.84))   # collar
        d.polygon([(W - 0.62 * PX, 0), (W / 2 + 0.1 * PX, 0.1 * PX), (W / 2 + 0.2 * PX, 0.2 * PX)], fill=shade(shirt, 0.84))
        d.rectangle([0.22 * PX, 1.22 * PX, 0.62 * PX, 1.28 * PX], fill=shade(top, 0.6))                         # welt pockets
        d.rectangle([W - 0.62 * PX, 1.22 * PX, W - 0.22 * PX, 1.28 * PX], fill=shade(top, 0.6))
    T['front'] = f
    b = ptile(2, 2, top, c.get('pat')); d = ImageDraw.Draw(b); W, H = b.size
    if c['top'] == 'hoodie':
        d.rectangle([0, H - 0.18 * PX, W, H], fill=dark)
        d.rounded_rectangle([0.34 * PX, -0.2 * PX, W - 0.34 * PX, 0.62 * PX], radius=40, fill=shade(top, 0.9), outline=dark, width=5)  # hood lying on the back
        d.line([W / 2, 0, W / 2, 0.55 * PX], fill=dark, width=4)
    elif c['top'] == 'vest':
        d.rectangle([0, 0, W, H], fill=shade(top, 0.86))
        d.rectangle([0.5 * PX, 1.3 * PX, W - 0.5 * PX, 1.4 * PX], fill=shade(top, 0.6))                         # back belt
        d.rectangle([0.7 * PX, 0, W - 0.7 * PX, 0.12 * PX], fill=trim)
    else:
        d.rectangle([0, H - 0.14 * PX, W, H], fill=shade(top, 0.84))
    T['back'] = b
    for k in ('left', 'right'):
        s = ptile(1, 2, top, c.get('pat')); d = ImageDraw.Draw(s); W, H = s.size
        if c['top'] == 'hoodie':
            d.rectangle([0, H - 0.18 * PX, W, H], fill=dark)
        seam(d, [(W / 2, 0), (W / 2, H)], shade(top, 0.82), 4)
        T[k] = s
    T['top'] = tile(2, 1, shade(top, 0.95)); T['bottom'] = tile(2, 1, shade(rgb(c['pants_c']), 0.9))
    return T


def arm_tiles(c, side):
    top = rgb(c['top_c']); skin = rgb(c['skin'])
    sleeve = rgb(c['sleeve']) if c.get('sleeve') else (rgb(c['trim']) if c['top'] == 'vest' else top)          # Mr. Pell: white shirt sleeves under the waistcoat
    T = {}
    for k in ('front', 'back', 'left', 'right'):
        t = ptile(1, 2, sleeve, c.get('sleeve_pat') if c['top'] == 'vest' else c.get('pat')); d = ImageDraw.Draw(t); W, H = t.size
        d.rectangle([0, H - 0.3 * PX, W, H], fill=skin)                                  # the hand = bottom of the block
        cuff = shade(sleeve, 0.8) if c['top'] != 'vest' else shade(sleeve, 0.9)
        d.rectangle([0, H - 0.46 * PX, W, H - 0.3 * PX], fill=cuff)
        if c['top'] in ('hoodie', 'cardigan'):
            for x in range(0, W, 10):
                d.line([x, H - 0.46 * PX, x, H - 0.3 * PX], fill=shade(sleeve, 0.7), width=2)
        if k in ('front', 'back'):
            seam(d, [(W / 2, 0.1 * PX), (W / 2, H - 0.5 * PX)], shade(sleeve, 0.86), 3)
        T[k] = t
    T['top'] = tile(1, 1, sleeve); T['bottom'] = tile(1, 1, skin)
    return T


def leg_tiles(c, side):
    pc = rgb(c['pants_c']); sh = rgb(c['shoe'])
    T = {}
    for k in ('front', 'back', 'left', 'right'):
        t = tile(1, 2, pc); d = ImageDraw.Draw(t); W, H = t.size
        if c['pants'] == 'jeans':
            seam(d, [(W * (0.9 if side == 'r' else 0.1), 0), (W * (0.9 if side == 'r' else 0.1), H)], (214, 168, 70), 3)   # outer seam stitching
            if k == 'front':
                d.line([(W * 0.12, 0.08 * PX), (W * 0.5, 0.3 * PX)], fill=shade(pc, 0.7), width=5)                         # front pocket
            d.rectangle([0, H - 0.4 * PX, W, H - 0.32 * PX], fill=shade(pc, 0.8))                                          # turned-up hem
        else:
            seam(d, [(W / 2, 0), (W / 2, H - 0.3 * PX)], shade(pc, 0.8), 4)                                               # trouser crease
        ht = 0.3 if c['pants'] == 'jeans' else 0.22
        d.rectangle([0, H - ht * PX, W, H], fill=sh)                                                                      # shoes
        d.rectangle([0, H - 0.07 * PX, W, H], fill=shade(sh, 0.78) if sum(sh) > 600 else shade(sh, 0.6))                  # sole line
        if c.get('stripe') and k in ('left', 'right'):
            d.line([(W * 0.15, H - 0.12 * PX), (W * 0.85, H - 0.22 * PX)], fill=rgb(c['stripe']), width=10)
        if k == 'front' and c['pants'] == 'jeans':
            d.line([(W * 0.2, H - 0.24 * PX), (W * 0.8, H - 0.24 * PX)], fill=(200, 200, 205), width=4)                     # lace line
        T[k] = t
    T['top'] = tile(1, 1, pc); T['bottom'] = tile(1, 1, shade(sh, 0.6))
    return T


def head_tiles(c):
    sk = rgb(c['skin'])
    return {k: tile(1.2, 1.2, sk) for k in ('front', 'back', 'left', 'right', 'top', 'bottom')}


# ------------------------------------------------------------------ face decals (classic style, original drawings)
EXPR = ('neutral', 'smile', 'uneasy', 'scared', 'terrified', 'blink', 'hollow', 'grin',       # v8: hollow/grin = entity faces
        'shock', 'panic', 'confused', 'scream', 'blank', 'void')   # v9 (2027-01-01): reactions + faceless + the Guest's black-hole face


def entity_face(c, expr):
    """v8 (owner brief 2027-01-01: 'make supernatural events visually frightening'). PG-13, no gore.
    hollow = tall black void eyes with a tiny white pinprick and a dark tear streak, no brows, a far-too-wide stitched smile.
    grin   = unblinking eyes with a white ring and the same too-wide smile (the 'copy' tell)."""
    S = 2000; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ink = (10, 8, 10, 255); cx, ey = 981, 860; gap = 160
    if expr == 'void':                       # the Guest's scream: two black holes and a black-hole mouth, nothing else
        for sx in (-1, 1):
            x = cx + sx * gap
            d.ellipse([x - 96, ey - 150, x + 96, ey + 170], fill=ink)
        d.ellipse([cx - 170, 1080, cx + 170, 1560], fill=ink)
        k = 1.6; c0 = (981, 1010)
        return im.transform((S, S), Image.AFFINE, (1 / k, 0, c0[0] - c0[0] / k, 0, 1 / k, c0[1] - c0[1] / k), resample=Image.BICUBIC)
    for sx in (-1, 1):
        x = cx + sx * gap
        if expr == 'hollow':
            d.ellipse([x - 92, ey - 170, x + 92, ey + 150], fill=ink)
            d.ellipse([x - 10 + sx * 6, ey - 30, x + 10 + sx * 6, ey - 8], fill=(255, 255, 255, 255))
            d.polygon([(x - 34, ey + 120), (x + 2, ey + 128), (x - 22, ey + 290), (x - 30, ey + 290)], fill=(10, 8, 10, 210))
        else:
            d.ellipse([x - 88, ey - 150, x + 88, ey + 150], fill=ink)
            d.ellipse([x - 66, ey - 128, x + 66, ey + 128], fill=(255, 255, 255, 255))
            d.ellipse([x - 26, ey - 30, x + 26, ey + 30], fill=ink)
    my = 1215
    d.chord([cx - 330, my - 160, cx + 330, my + 170], 0, 180, fill=ink)
    d.chord([cx - 300, my - 135, cx + 300, my + 120], 0, 180, fill=(238, 232, 220, 255))
    for k in range(-6, 7):
        xk = cx + k * 44
        d.line([xk, my - 10, xk, my + 100 - abs(k) * 9], fill=ink, width=10)
    d.line([cx - 300, my + 2, cx + 300, my + 2], fill=ink, width=12)
    k = 1.6; c0 = (981, 1010)
    return im.transform((S, S), Image.AFFINE, (1 / k, 0, c0[0] - c0[0] / k, 0, 1 / k, c0[1] - c0[1] / k), resample=Image.BICUBIC)


def face(c, expr):
    """2000 px transparent decal. Classic style: solid black vertical oval eyes with one hard catchlight, short thick
    brows, a thin line mouth. No iris colour, no blush, no lid shading."""
    F = c['face']; S = 2000
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ink = (18, 16, 18, 255); cx, ey = 981, 860
    if expr in ('hollow', 'grin', 'void'):
        return entity_face(c, expr)
    if expr == 'blank':                      # faceless: the skin only (the twist in EP01)
        return im
    ew, eh, gap = 62, 118, 150
    if expr in ('scared', 'terrified', 'shock', 'panic', 'scream'):
        ew, eh = {'scared': (74, 138), 'terrified': (84, 156), 'shock': (82, 150), 'panic': (86, 158), 'scream': (90, 164)}[expr]
    ring = expr in ('terrified', 'shock', 'panic', 'scream')
    for sx in (-1, 1):
        x = cx + sx * gap
        if expr == 'blink':
            d.line([x - 60, ey + 20, x + 60, ey + 20], fill=ink, width=22)
            continue
        if expr in ('scared', 'terrified', 'panic', 'scream'):       # v9: dark under-eye rings (fear reads at phone size)
            d.arc([x - ew - 26, ey - eh + 40, x + ew + 26, ey + eh + 46], 30, 150, fill=(60, 40, 50, 150), width=16)
        if ring:                                                    # white ring of panic around a small pupil
            d.ellipse([x - ew - 22, ey - eh - 22, x + ew + 22, ey + eh + 22], fill=ink)
            d.ellipse([x - ew, ey - eh, x + ew, ey + eh], fill=(255, 255, 255, 255))
            pr = 18 if expr == 'shock' else 30
            py = ey - 10 if expr != 'panic' else ey + 6 * sx
            d.ellipse([x - pr + (10 * sx if expr == 'panic' else 0), py - pr - 4, x + pr + (10 * sx if expr == 'panic' else 0), py + pr + 4], fill=ink)
        else:
            d.ellipse([x - ew, ey - eh, x + ew, ey + eh], fill=ink)
            d.ellipse([x - ew * 0.55, ey - eh * 0.62, x - ew * 0.05, ey - eh * 0.2], fill=(255, 255, 255, 255))
        if F.get('lash') and expr != 'blink':
            d.line([x + sx * ew * 0.6, ey - eh * 0.78, x + sx * (ew + 34), ey - eh - 24], fill=ink, width=16)
        # brows
        by = ey - eh - 70
        bc = rgb(F['brow']) + (255,)
        if expr in ('uneasy', 'scared', 'terrified', 'panic', 'scream'):   # worried: inner ends up
            lift = 46 if expr in ('panic', 'scream') else 26
            d.line([x - sx * 70, by - lift, x + sx * 70, by + 14], fill=bc, width=30)
        elif expr == 'shock':                                       # both brows shot up, straight
            d.line([x - 70, by - 50, x + 70, by - 58], fill=bc, width=28)
        elif expr == 'confused':                                    # one up, one down
            d.line([x - 70, by - (44 if sx > 0 else -10), x + 70, by - (60 if sx > 0 else -18)], fill=bc, width=28)
        else:
            d.line([x - 70, by, x + 70, by], fill=bc, width=28)
    if F.get('glasses'):
        gc = (34, 26, 22, 255)
        for sx in (-1, 1):
            x = cx + sx * gap
            d.rounded_rectangle([x - 118, ey - 120, x + 118, ey + 112], radius=40, outline=gc, width=22)
        d.line([cx - 32, ey - 30, cx + 32, ey - 30], fill=gc, width=20)
    my = 1245
    mc = rgb(F.get('lips') or F['mouth']) + (255,)
    if F.get('stache'):
        st = rgb(F['stache']) + (255,)
        d.chord([cx - 150, my - 120, cx + 150, my + 10], 180, 360, fill=st)
        my += 40
    if expr == 'smile':
        d.arc([cx - 150, my - 140, cx + 150, my + 60], 20, 160, fill=mc, width=26)
    elif expr == 'neutral' or expr == 'blink':
        d.arc([cx - 110, my - 90, cx + 110, my + 30], 40, 140, fill=mc, width=24)
    elif expr == 'uneasy':
        d.line([cx - 80, my, cx + 70, my - 14], fill=mc, width=24)
    elif expr == 'scared':
        d.ellipse([cx - 52, my - 50, cx + 52, my + 80], fill=mc)
    elif expr == 'terrified':
        d.chord([cx - 120, my - 70, cx + 120, my + 170], 180, 360, fill=mc)
        d.rectangle([cx - 120, my + 40, cx + 120, my + 50], fill=(0, 0, 0, 0))
        d.ellipse([cx - 120, my - 40, cx + 120, my + 150], fill=mc)
        d.rectangle([cx - 80, my - 40, cx + 80, my - 8], fill=(250, 250, 250, 255))
    elif expr == 'shock':                                           # tall small 'o'
        d.ellipse([cx - 44, my - 40, cx + 44, my + 110], fill=mc)
    elif expr == 'confused':                                        # wavy, pulled to one side
        d.line([(cx - 90, my), (cx - 40, my - 16), (cx + 10, my + 6), (cx + 60, my - 12), (cx + 100, my - 4)], fill=mc, width=22, joint='curve')
    elif expr in ('panic', 'scream'):                               # wide open, teeth on top; scream is huge
        w_, h_ = (110, 150) if expr == 'panic' else (150, 250)
        d.ellipse([cx - w_, my - 60, cx + w_, my - 60 + h_ + 60], fill=mc)
        d.chord([cx - w_ + 24, my - 52, cx + w_ - 24, my + 30], 180, 360, fill=(250, 250, 250, 255))
        if expr == 'panic':                                         # a sweat drop
            d.polygon([(cx + 300, ey - 60), (cx + 330, ey + 20), (cx + 270, ey + 20)], fill=(150, 210, 255, 230))
            d.ellipse([cx + 268, ey, cx + 332, ey + 62], fill=(150, 210, 255, 230))
    k = 1.6; c0 = (981, 1010)                   # enlarge about the face centre: features fill the front like classic decals
    return im.transform((S, S), Image.AFFINE, (1 / k, 0, c0[0] - c0[0] / k, 0, 1 / k, c0[1] - c0[1] / k), resample=Image.BICUBIC)


# ------------------------------------------------------------------ bake tiles into the rig UV atlas by 3D position
PART = {'Torso': ('torso', (-1, 1), (-0.5, 0.5), (2, 4)), 'Right Arm': ('arm_r', (1, 2), (-0.5, 0.5), (2, 4)),
        'Left Arm': ('arm_l', (-2, -1), (-0.5, 0.5), (2, 4)), 'Right Leg': ('leg_r', (0, 1), (-0.5, 0.5), (0, 2)),
        'Left Leg': ('leg_l', (-1, 0), (-0.5, 0.5), (0, 2)), 'Head': ('head', (-0.6, 0.6), (-0.6, 0.6), (3.9, 5.1))}


def face_st(n, p, bx, by, bz):
    """dominant face + (s, t) in [0,1] as seen from outside that face (s left->right, t bottom->top)"""
    ax = int(np.argmax(np.abs(n))); sg = n[ax] > 0
    x, y, z = p
    X = (x - bx[0]) / (bx[1] - bx[0]); Y = (y - by[0]) / (by[1] - by[0]); Z = (z - bz[0]) / (bz[1] - bz[0])
    if ax == 1:
        return ('front', 1 - X, Z) if sg else ('back', X, Z)
    if ax == 0:
        return ('right', Y, Z) if sg else ('left', 1 - Y, Z)       # 'right' = the wearer's right side (+X)
    return ('top', 1 - X, Y) if sg else ('bottom', 1 - X, 1 - Y)


def bake(uvw, tiles_for, out_path, skin):
    A = np.zeros((ATLAS, ATLAS, 3), np.float32); M = np.zeros((ATLAS, ATLAS), bool)
    A[:] = rgb(skin)
    for obj, rec in uvw.items():
        if obj not in PART or rec.get('hide'):
            continue
        key, bx, by, bz = PART[obj]
        T = tiles_for(key)
        arrs = {k: np.asarray(v).astype(np.float32) for k, v in T.items()}
        for f in rec['uvs']['Faceless']:
            uv = np.array(f['uv']); co = np.array(f['co']); n = np.array(f['n'])
            for i in range(1, len(uv) - 1):
                tri = [0, i, i + 1]
                P = uv[tri] * [ATLAS, ATLAS]; P[:, 1] = ATLAS - P[:, 1]
                x0, y0 = np.floor(P.min(0)).astype(int) - 1; x1, y1 = np.ceil(P.max(0)).astype(int) + 1
                x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, ATLAS - 1), min(y1, ATLAS - 1)
                if x1 < x0 or y1 < y0:
                    continue
                gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
                (ax_, ay_), (bx_, by_), (cx_, cy_) = P
                den = (by_ - cy_) * (ax_ - cx_) + (cx_ - bx_) * (ay_ - cy_)
                if abs(den) < 1e-9:
                    continue
                l1 = ((by_ - cy_) * (gx - cx_) + (cx_ - bx_) * (gy - cy_)) / den
                l2 = ((cy_ - ay_) * (gx - cx_) + (ax_ - cx_) * (gy - cy_)) / den
                l3 = 1 - l1 - l2
                ins = (l1 >= -0.02) & (l2 >= -0.02) & (l3 >= -0.02)
                if not ins.any():
                    continue
                W3 = co[tri]
                px = l1[ins] * W3[0, 0] + l2[ins] * W3[1, 0] + l3[ins] * W3[2, 0]
                py = l1[ins] * W3[0, 1] + l2[ins] * W3[1, 1] + l3[ins] * W3[2, 1]
                pz = l1[ins] * W3[0, 2] + l2[ins] * W3[1, 2] + l3[ins] * W3[2, 2]
                fname, s, t = face_st(n, (px, py, pz), bx, by, bz)
                im = arrs[fname]; h, w = im.shape[:2]
                sx = np.clip((s * w).astype(int), 0, w - 1); ty = np.clip(((1 - t) * h).astype(int), 0, h - 1)
                yy, xx = gy[ins].astype(int), gx[ins].astype(int)
                A[yy, xx] = im[ty, sx]; M[yy, xx] = True
    # dilate painted texels into the gaps so UV seams never show the fill colour (normalised box blur of painted texels only)
    cur = A.copy(); cm = M.copy()
    for _ in range(8):
        w = cm.astype(np.float32)
        num = np.asarray(Image.fromarray(np.clip(cur * w[..., None], 0, 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(2))).astype(np.float32)
        den = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(2))).astype(np.float32)[..., None] / 255
        grow = (den[..., 0] > 0.04) & ~cm
        cur[grow] = (num / np.maximum(den, 1e-3))[grow]
        cm = cm | grow
    img = Image.fromarray(np.clip(cur, 0, 255).astype(np.uint8))
    img.save(out_path)


def build(uvw_path, out, chars):
    uvw = json.load(open(uvw_path))
    os.makedirs(out, exist_ok=True)
    for ch in chars:
        c = CAST[ch]
        cache = {}

        def tiles_for(key):
            if key not in cache:
                cache[key] = {'torso': lambda: torso_tiles(c), 'arm_l': lambda: arm_tiles(c, 'l'), 'arm_r': lambda: arm_tiles(c, 'r'),
                              'leg_l': lambda: leg_tiles(c, 'l'), 'leg_r': lambda: leg_tiles(c, 'r'), 'head': lambda: head_tiles(c)}[key]()
                cache[key] = {k: soft_noise(cloth_shade(v, key, k, c), 3, seed=hash(key) % 97) for k, v in cache[key].items()}
            return cache[key]
        bake(uvw, tiles_for, f'{out}/{ch}_body.png', c['skin'])
        for e in EXPR:
            face(c, e).save(f'{out}/{ch}_face_{e}.png')
        print('painted', ch)


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2], sys.argv[3:] or list(CAST))
