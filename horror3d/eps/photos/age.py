"""Ages the raw photo renders into old flash snapshots: soft lens, faded film colour, flash falloff,
grain, dust + scratches, a date stamp, a yellowed paper border. Deterministic (seeded)."""
import sys, os, numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'hallway', 'assets')
STAMPS = {1: "'09  7 12", 2: "'11  6  3", 3: "'14 11 27", 4: "'17 12 24", 5: "'21  4 18"}
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
for n in range(1, 8):
    p = os.path.join(D, 'photo_%d_raw.png' % n)
    if not os.path.exists(p):
        continue
    rng = np.random.default_rng(n * 11)
    im = Image.open(p).convert('RGB')
    W, H = im.size
    im = im.resize((W // 2, H // 2), Image.LANCZOS).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.7))
    a = np.asarray(im).astype(np.float32) / 255
    # film: lifted blacks, crushed highlights, warm-magenta cast, lower saturation
    g = a.mean(axis=2, keepdims=True)
    a = g + (a - g) * 0.72
    a = 0.06 + a * 0.86
    a *= np.array([1.06, 0.97, 0.86])
    # flash falloff (bright centre) + corner darkening of a cheap lens
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot((xx - W / 2) / (W / 2), (yy - H * 0.45) / (H / 2))
    a *= (1.08 - 0.42 * np.clip(r, 0, 1.4) ** 2)[..., None]
    # grain (chroma + luma)
    a += rng.normal(0, 0.035, (H, W, 1)) + rng.normal(0, 0.012, (H, W, 3))
    a = np.clip(a, 0, 1)
    im = Image.fromarray((a * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for i in range(int(rng.integers(6, 14))):   # dust specks + hair-thin scratches
        x, y = rng.integers(0, W), rng.integers(0, H)
        d.ellipse([x, y, x + rng.integers(1, 4), y + rng.integers(1, 4)], fill=(235, 228, 210))
    for i in range(1):
        x = int(rng.integers(0, W)); d.line([(x, 0), (x + int(rng.integers(-30, 30)), H)], fill=(205, 198, 180), width=1)
    if n in STAMPS:   # orange LED date stamp
        f = ImageFont.truetype(FONT, max(18, H // 22))
        tx, ty = W - int(W * 0.34), H - int(H * 0.1)
        for gx in (-2, 2):
            d.text((tx + gx, ty), STAMPS[n], font=f, fill=(120, 40, 0))
        d.text((tx, ty), STAMPS[n], font=f, fill=(255, 140, 30))
    # paper border, slightly yellowed
    B = int(min(W, H) * 0.05)
    out = Image.new('RGB', (W + B * 2, H + B * 2), (226, 218, 196))
    out.paste(im, (B, B))
    out.save(os.path.join(D, 'photo_%d.png' % n))
    print('aged', n, out.size)
