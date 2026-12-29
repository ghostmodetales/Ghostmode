"""ages ph_sleep_raw.png into the polaroid print (same look values as ep01 photos_post 'sleep')."""
import os, numpy as np
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
fade, warm, sat, vig, grain = 0.03, (0.95, 1.02, 1.06), 0.8, 0.5, 7
im = np.asarray(Image.open(os.path.join(A, 'ph_sleep_raw.png')).convert('RGB')).astype(np.float32) / 255
h, w, _ = im.shape
lum = im @ np.array([0.299, 0.587, 0.114], np.float32)
im = lum[..., None] + (im - lum[..., None]) * sat
im = im * np.array(warm, np.float32)
im = im * (1 - fade) + fade * np.array([0.92, 0.88, 0.8], np.float32)
yy, xx = np.mgrid[0:h, 0:w]
r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
im = im * (1 - vig * np.clip(r - 0.55, 0, 1) ** 1.6)[..., None]
im = im + np.random.default_rng(7).normal(0, grain / 255, im.shape).astype(np.float32)
Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(os.path.join(A, 'ph_sleep.png'))
