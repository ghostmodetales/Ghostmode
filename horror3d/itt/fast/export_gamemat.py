"""Export our v8 game surface maps (fast/rbxmat.py pattern x CC0 photo detail) as tiling luminance PNGs for the
reels engine: <out>/<cat>.png, value = 0.8 x luminance (tint it in three.js with color = base x 1.25)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbxmat
from PIL import Image
out = sys.argv[-1]; os.makedirs(out, exist_ok=True)
for cat in ('planks', 'floor', 'paint', 'brick', 'siding', 'shingle', 'grass', 'slabs', 'bark', 'leaves', 'asphalt'):
    det = rbxmat.detail(cat)
    lum = det if cat in rbxmat.PHOTO_ONLY else rbxmat.pattern(cat) * det
    Image.fromarray((np.clip(lum * 0.8, 0, 1) * 255).astype(np.uint8), 'L').save(os.path.join(out, cat + '.png'))
    print(cat, round(float(lum.mean()), 3))
