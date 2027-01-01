"""Age the in-story photos (EP01r): python3 photos.py <frames dir> [tags]
The PHOTO shots of ep01r.py are single frames rendered by the fast player (1080x1440); this crops them to a 4:3 print,
then ages them: fade + warm cast, soft vignette, grain, an orange date stamp; 1987 is sepia with scratches.
Output: assets/ph_<tag>.png (1024x768), used by the shop wall, the counter prints, the slid photo and the fridge."""
import sys, os, glob, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv += [] ; FR = sys.argv[1]
import json
TM = json.load(open(os.path.join(HERE, 'vo', 'timing.json')))['lines']
end_story = int(round((TM[-1]['start'] + TM[-1]['dur'] + 0.9) * 30)) + 1
TAGS = ['ph8', 'ph9', 'ph10', 'ph11', 'ph12', 'ph87', 'phfam', 'phsleep']
F0 = end_story + 20
STAMP = {'ph8': "'19 10 14", 'ph9': "'20 10 14", 'ph10': "'21 10 14", 'ph11': "'22 10 14", 'ph12': "'23 10 14",
         'ph87': "'87 6 02", 'phfam': "'23 10 15", 'phsleep': "03:13"}
FONT = os.path.join(HERE, '..', '..', '..', 'studio', 'fonts', 'Oswald-Bold.ttf')
want = sys.argv[2].split(',') if len(sys.argv) > 2 else TAGS


def age(im, tag, rng):
    a = np.asarray(im.convert('RGB')).astype(np.float32) / 255.0
    h, w, _ = a.shape
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    old = {'ph8': 0.55, 'ph9': 0.45, 'ph10': 0.35, 'ph11': 0.25, 'ph12': 0.1, 'ph87': 1.0, 'phfam': 0.0, 'phsleep': 0.05}[tag]
    if tag == 'ph87':
        g = a @ np.array([0.3, 0.59, 0.11])
        a = np.stack([g * 1.07 + 0.06, g * 0.9 + 0.04, g * 0.66 + 0.02], -1)
    a = a * (1 - 0.22 * old) + np.array([0.1, 0.07, 0.02]) * old                     # fade toward warm paper
    a = a * (1 - (0.18 + 0.25 * old) * np.clip(r - 0.55, 0, 1) ** 1.5)[..., None]   # vignette
    if tag == 'phsleep':                                                           # a flash photo in the dark
        a = a * (1.25 - 0.9 * np.clip(r, 0, 1.2))[..., None]
    a += rng.normal(0, 0.018 + 0.03 * old, a.shape[:2])[..., None]                  # grain
    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(out)
    if tag == 'ph87':
        for _ in range(9):
            x = rng.uniform(0, w); d.line([(x, 0), (x + rng.uniform(-30, 30), h)], fill=(200, 186, 160), width=1)
    f = ImageFont.truetype(FONT, 46)
    d.text((w - 250, h - 80), STAMP[tag], font=f, fill=(255, 140, 30))
    return out.filter(ImageFilter.GaussianBlur(0.6 + 0.6 * old))


os.makedirs(os.path.join(HERE, 'assets'), exist_ok=True)
for k, tag in enumerate(TAGS):
    if tag not in want:
        continue
    p = os.path.join(FR, 'f_%04d.png' % (F0 + 4 * k))
    im = Image.open(p)
    w, h = im.size
    ch = int(w * 0.75); y0 = int((h - ch) * 0.3)
    im = im.crop((0, y0, w, y0 + ch)).resize((1024, 768), Image.LANCZOS)
    age(im, tag, np.random.default_rng(k)).save(os.path.join(HERE, 'assets', 'ph_%s.png' % tag))
    print('PHOTO', tag, p)
