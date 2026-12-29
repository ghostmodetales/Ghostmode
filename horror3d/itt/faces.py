"""Face expression atlases for the Ashwood folk (system python3 + PIL). 4x4 cells of 512 px, transparent bg.
Original design: big oval eyes with coloured iris + 2 catchlights, thick soft brows, a sculpted-looking mouth."""
from PIL import Image, ImageDraw, ImageFilter
import math, sys, os
C = 512
EXPR = ['neutral', 'smile', 'happy', 'worried', 'scared', 'shock', 'sad', 'angry',
        'suspicious', 'blink', 'talk_a', 'talk_o', 'look_l', 'look_r', 'terrified', 'relief']

def draw_cell(d, ox, oy, e, iris, brow_c, lip_c, blush):
    S = 4  # supersample handled outside; here coordinates in 512 space * S
    def P(x, y): return (ox + x * S, oy + y * S)
    def ell(cx, cy, rx, ry, **kw): d.ellipse([P(cx - rx, cy - ry), P(cx + rx, cy + ry)], **kw)
    ink = (34, 22, 20, 255)
    # ---------- eyes
    eye = dict(neutral=(48, 58, 0, 0, 1.0), smile=(48, 52, 0, 0, 1.0), happy=(48, 0, 0, 0, 1.0), worried=(50, 62, 0, 4, 0.95),
               scared=(56, 70, 0, 0, 0.7), shock=(62, 78, 0, 0, 0.45), sad=(46, 50, 0, 8, 1.0), angry=(48, 40, 0, -2, 0.9),
               suspicious=(48, 26, 0, 2, 1.0), blink=(48, 0, 0, 0, 1), talk_a=(48, 58, 0, 0, 1.0), talk_o=(50, 62, 0, 0, 0.9),
               look_l=(48, 58, -16, 0, 1.0), look_r=(48, 58, 16, 0, 1.0), terrified=(60, 78, 0, 4, 0.4), relief=(48, 0, 0, 0, 1))[e]
    rx, ry, px, py, ps = eye
    for sx in (-1, 1):
        cx, cy = 256 + sx * 92, 232
        if ry == 0:                                  # closed: happy arcs (up) or lids (down)
            up = e in ('happy', 'relief')
            box = [P(cx - rx, cy - 30), P(cx + rx, cy + 30)]
            d.arc(box, 200 if up else 20, 340 if up else 160, fill=ink, width=12 * S)
            if e == 'blink':
                d.line([P(cx - rx, cy + 4), P(cx + rx, cy + 4)], fill=ink, width=11 * S)
            continue
        ell(cx, cy, rx + 7, ry + 7, fill=ink)
        ell(cx, cy, rx, ry, fill=(250, 248, 244, 255))
        ir = min(rx, ry) * 0.72 * (1.0 if ps >= 0.9 else 0.85)
        icx, icy = cx + px, cy + py + 4
        ell(icx, icy, ir, ir * 1.05, fill=iris + (255,))
        ell(icx, icy + ir * 0.25, ir * 0.8, ir * 0.7, fill=tuple(int(c * 0.72) for c in iris) + (255,))
        ell(icx, icy, ir * 0.48 * ps, ir * 0.5 * ps, fill=(12, 10, 12, 255))
        ell(icx - ir * 0.32, icy - ir * 0.36, ir * 0.24, ir * 0.24, fill=(255, 255, 255, 255))
        ell(icx + ir * 0.3, icy + ir * 0.28, ir * 0.1, ir * 0.1, fill=(255, 255, 255, 235))
        if e == 'suspicious' or e == 'angry':        # heavy upper lid
            lid = ry * (0.55 if e == 'suspicious' else 0.35)
            d.rectangle([P(cx - rx - 8, cy - ry - 8), P(cx + rx + 8, cy - ry + lid)], fill=(0, 0, 0, 0))
            d.line([P(cx - rx - 2, cy - ry + lid), P(cx + rx + 2, cy - ry + lid + (sx * 6 if e == 'angry' else 0))], fill=ink, width=9 * S)
        if e in ('sad', 'terrified'):                # tear
            ell(cx + sx * 20, cy + ry + 26, 9, 14, fill=(150, 210, 255, 230))
    # ---------- brows
    br = dict(neutral=(0, 0), smile=(-4, 0), happy=(-8, 0), worried=(6, 18), scared=(-14, 16), shock=(-26, 4), sad=(4, 20),
              angry=(10, -22), suspicious=(4, -10), blink=(0, 0), talk_a=(-2, 0), talk_o=(-6, 4), look_l=(0, 0), look_r=(0, 0),
              terrified=(-18, 24), relief=(-2, 8))[e]
    lift, tilt = br
    for sx in (-1, 1):
        cx, cy = 256 + sx * 92, 232 - 84 + lift - (eye[1] - 58) * 0.4
        x0, x1 = cx - 46, cx + 46
        yin, yout = cy - tilt * 0.5, cy + tilt * 0.5           # inner end is the one toward the centre
        a, b = (P(x1, yin), P(x0, yout)) if sx < 0 else (P(x0, yin), P(x1, yout))
        d.line([a, b], fill=brow_c + (255,), width=17 * S)
        for p in (a, b): ell((p[0] - ox) / S, (p[1] - oy) / S, 8.5, 8.5, fill=brow_c + (255,))
    # ---------- blush
    for sx in (-1, 1):
        ell(256 + sx * 128, 318, 34, 16, fill=blush + (70 if e not in ('happy', 'relief', 'smile') else 110,))
    # ---------- mouth
    mx, my = 256, 372
    dark, tongue, teeth = (70, 18, 26, 255), (214, 92, 96, 255), (250, 248, 240, 255)
    if e in ('neutral', 'look_l', 'look_r', 'blink'):
        d.line([P(mx - 30, my), P(mx + 30, my)], fill=ink, width=9 * S)
    elif e in ('smile', 'relief'):
        d.arc([P(mx - 46, my - 44), P(mx + 46, my + 14)], 25, 155, fill=ink, width=9 * S)
    elif e == 'happy':
        d.chord([P(mx - 56, my - 40), P(mx + 56, my + 46)], 0, 180, fill=dark)
        d.chord([P(mx - 50, my - 36), P(mx + 50, my + 10)], 0, 180, fill=teeth)
        ell(mx, my + 32, 24, 10, fill=tongue)
    elif e in ('worried', 'sad'):
        d.arc([P(mx - 36, my - 4), P(mx + 36, my + 40)], 205, 335, fill=ink, width=9 * S)
        if e == 'worried': d.line([P(mx + 26, my + 4), P(mx + 40, my - 2)], fill=ink, width=6 * S)
    elif e == 'angry':
        d.rounded_rectangle([P(mx - 44, my - 10), P(mx + 44, my + 18)], radius=10 * S, fill=dark)
        d.rectangle([P(mx - 38, my - 6), P(mx + 38, my + 4)], fill=teeth)
    elif e == 'suspicious':
        d.line([P(mx - 34, my + 6), P(mx + 30, my - 6)], fill=ink, width=9 * S)
    elif e in ('scared', 'talk_a'):
        h = 26 if e == 'talk_a' else 34
        ell(mx, my + 6, 34, h, fill=dark)
        ell(mx, my + 6 + h * 0.55, 20, h * 0.35, fill=tongue)
        d.chord([P(mx - 30, my + 6 - h), P(mx + 30, my + 6 - h * 0.2)], 180, 360, fill=teeth)
    elif e in ('shock', 'talk_o'):
        r = 30 if e == 'shock' else 20
        ell(mx, my + 10, r * 0.8, r * 1.15, fill=dark)
        ell(mx, my + 10 + r * 0.6, r * 0.5, r * 0.35, fill=tongue)
    elif e == 'terrified':
        d.polygon([P(mx - 60, my - 14), P(mx + 60, my - 14), P(mx + 40, my + 56), P(mx - 40, my + 56)], fill=dark)
        d.rectangle([P(mx - 56, my - 14), P(mx + 56, my - 2)], fill=teeth)
        ell(mx, my + 44, 30, 12, fill=tongue)

def atlas(path, iris=(92, 140, 210), brow=(70, 46, 30), lip=(190, 90, 90), blush=(240, 120, 130)):
    S = 4
    im = Image.new('RGBA', (C * 4 * S, C * 4 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, e in enumerate(EXPR):
        draw_cell(d, (i % 4) * C * S, (i // 4) * C * S, e, iris, brow, lip, blush)
    im = im.resize((C * 4, C * 4), Image.LANCZOS)
    im.save(path)

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    atlas(f'{out}/face_kid.png', iris=(96, 150, 220), brow=(84, 52, 30))
    atlas(f'{out}/face_mom.png', iris=(80, 150, 110), brow=(120, 70, 40))
    atlas(f'{out}/face_dad.png', iris=(110, 90, 60), brow=(60, 40, 28))
    atlas(f'{out}/face_pell.png', iris=(120, 120, 130), brow=(200, 200, 205))
    atlas(f'{out}/face_folk.png', iris=(90, 80, 70), brow=(50, 36, 26))
    # preview on skin
    im = Image.open(f'{out}/face_kid.png'); bg = Image.new('RGBA', im.size, (243, 200, 160, 255)); bg.alpha_composite(im)
    bg.convert('RGB').resize((1024, 1024)).save(f'{out}/_face_preview.jpg')
