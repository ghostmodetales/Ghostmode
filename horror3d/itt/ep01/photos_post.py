"""ages the raw photo renders into prints: fade, colour cast, vignette, grain, date stamps. system python3 + PIL + numpy.
ph_<k>_raw.png -> ph_<k>.png"""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, 'assets')
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
STAMP = {'bd8': "10 14 '22", 'bd9': "10 14 '23", 'bd10': "10 14 '24", 'bd11': "10 14 '25", 'bd12': "10 14 '26", 'y1987': "10 14 '87"}
LOOK = {  # fade, warm(r,g,b mult), sat, vignette, grain, sepia
    'y1987': (0.22, (1.08, 0.98, 0.82), 0.25, 0.55, 9, True),
    'bd8': (0.12, (1.06, 1.0, 0.9), 0.85, 0.35, 5, False),
    'bd9': (0.10, (1.05, 1.0, 0.92), 0.9, 0.35, 5, False),
    'bd10': (0.08, (1.04, 1.0, 0.94), 0.92, 0.32, 4, False),
    'bd11': (0.06, (1.03, 1.0, 0.95), 0.95, 0.3, 4, False),
    'bd12': (0.04, (1.02, 1.0, 0.97), 1.0, 0.28, 3, False),
    'wed': (0.12, (1.06, 1.0, 0.9), 0.85, 0.35, 5, False),
    'school': (0.1, (1.04, 1.0, 0.95), 0.9, 0.3, 5, False),
    'sleep': (0.03, (0.95, 1.02, 1.06), 0.8, 0.5, 7, False),
    'final': (0.0, (1.02, 1.0, 0.98), 1.08, 0.2, 2, False),
    'final_cu': (0.0, (1.02, 1.0, 0.98), 1.08, 0.2, 3, False),
}
rng = np.random.default_rng(7)
for k, (fade, warm, sat, vig, grain, sepia) in LOOK.items():
    p = os.path.join(A, 'ph_%s_raw.png' % k)
    if not os.path.exists(p):
        continue
    im = np.asarray(Image.open(p).convert('RGB')).astype(np.float32) / 255
    h, w, _ = im.shape
    lum = im @ np.array([0.299, 0.587, 0.114], np.float32)
    im = lum[..., None] + (im - lum[..., None]) * sat
    if sepia:
        im = lum[..., None] * np.array([1.0, 0.86, 0.66], np.float32)
    im = im * np.array(warm, np.float32)
    im = im * (1 - fade) + fade * np.array([0.92, 0.88, 0.8], np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    im = im * (1 - vig * np.clip(r - 0.55, 0, 1) ** 1.6)[..., None]
    im = im + rng.normal(0, grain / 255, im.shape).astype(np.float32)
    out = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
    if sepia:   # scratches + dust
        d = ImageDraw.Draw(out)
        for i in range(14):
            x = int(rng.uniform(0, w)); d.line([(x, 0), (x + int(rng.uniform(-30, 30)), h)], fill=(235, 225, 200), width=1)
        for i in range(60):
            x, y = rng.uniform(0, w), rng.uniform(0, h); s = rng.uniform(1, 3)
            d.ellipse([x, y, x + s, y + s], fill=(40, 30, 20))
    if k in STAMP:
        f = ImageFont.truetype(FONT, int(h * 0.05))
        lay = Image.new('RGBA', out.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        tx, ty = int(w * 0.66), int(h * 0.88)
        d.text((tx, ty), STAMP[k], font=f, fill=(255, 140, 30, 235))
        glow = lay.filter(ImageFilter.GaussianBlur(4))
        out = Image.alpha_composite(Image.alpha_composite(out.convert('RGBA'), glow), lay).convert('RGB')
    out.save(os.path.join(A, 'ph_%s.png' % k))
    print('aged', k)
