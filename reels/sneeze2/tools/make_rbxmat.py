"""Game surface maps v10 (owner brief 2027-01-01, measured against Gneef's reference frames). Pure numpy, our own
procedural art, deterministic. Writes luminance PNGs into <out> for kit.gmat():
  fabric.png    chunky knit (the reference's bedding / pyjamas / doll gown look: rows of V-stitches, strong relief)
  woodgrain.png dark reddish planks with long grain lines and knots (the reference's bed frames and floors)
  plastic.png   near-flat smooth plastic with a faint top sheen (the reference's painted walls: flat pastel colour)
  usage: python3 make_rbxmat.py public/mat"""
import sys, numpy as np
from PIL import Image
N = 512
r = np.random.default_rng(11)
y, x = np.mgrid[0:N, 0:N].astype(np.float32)

def save(a, name, out, norm=True):
    if norm: a = (a - a.min()) / (a.max() - a.min() + 1e-6)
    a = np.clip(a, 0, 1)
    Image.fromarray((a * 255).astype(np.uint8), 'L').save(f'{out}/{name}.png')

def blur(a, k=2):
    for _ in range(k): a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    return a

def fabric():
    # stockinette knit: every stitch = two slanted oval loops leaning into a V; 16 columns x 22 rows per tile
    cw, rh = N / 16, N / 22
    u = (x % cw) / cw - 0.5; v = (y % rh) / rh - 0.5
    a = np.zeros_like(x)
    for side in (-1, 1):
        cx, ang = side * 0.22, side * 0.55
        du, dv = u - cx, v
        ru = du * np.cos(ang) - dv * np.sin(ang); rv = du * np.sin(ang) + dv * np.cos(ang)
        e = (ru / 0.2) ** 2 + (rv / 0.62) ** 2
        a = np.maximum(a, np.clip(1 - e, 0, 1) ** 0.6)
    ply = 0.85 + 0.15 * np.sin((x * 0.9 + y * 0.6))
    a = 0.5 + 0.5 * a * ply                              # soft relief: the colour stays bright like the reference bedding
    a += r.normal(0, 0.03, a.shape)
    return blur(a, 1)

def fbm(freq, oct=4, seed=0):
    rr = np.random.default_rng(seed); acc = np.zeros((N, N), np.float32); amp = 1
    for o in range(oct):
        f = freq * 2 ** o; g = rr.random((f + 1, f + 1)).astype(np.float32); g[-1] = g[0]; g[:, -1] = g[:, 0]
        gy, gx = y / N * f, x / N * f; i0, j0 = gy.astype(int), gx.astype(int); ty, tx = gy - i0, gx - j0
        ty, tx = ty * ty * (3 - 2 * ty), tx * tx * (3 - 2 * tx)
        acc += amp * ((g[i0, j0] * (1 - tx) + g[i0, j0 + 1] * tx) * (1 - ty) + (g[i0 + 1, j0] * (1 - tx) + g[i0 + 1, j0 + 1] * tx) * ty)
        amp *= 0.5
    return acc

def woodgrain():
    pw = N / 4                                            # 4 planks per tile, grain runs along x
    plank = np.floor(y / pw).astype(int); v = (y % pw) / pw
    n1, n2 = fbm(3, 4, 1), fbm(12, 3, 2)
    t = v * 9 + n1 * 3.2 + plank * 0.37                  # long, gently drifting growth rings
    rings = 0.5 + 0.5 * np.cos(t * 2 * np.pi)
    fine = 0.5 + 0.5 * np.sin((v * 90 + n2 * 6) * np.pi)  # fine pores
    tone = np.array([0.82, 0.95, 0.74, 0.9])[plank % 4]
    a = tone * (0.62 + 0.26 * rings ** 2.2 + 0.08 * fine)
    a -= 0.3 * ((v < 0.025) | (v > 0.975))                 # seams between planks
    off = np.array([0.1, 0.6, 0.35, 0.85])[plank % 4] * N
    a -= 0.3 * (((x + off) % N) < 2.5)                     # butt joints
    return a

def plastic():
    return 0.92 + 0.08 * (1 - y / N) + r.normal(0, 0.004, (N, N))

if __name__ == '__main__':
    out = sys.argv[1]
    save(fabric(), 'fabric', out, norm=False); save(woodgrain(), 'woodgrain', out); save(plastic(), 'plastic', out, norm=False)
    print('rbxmat v10: fabric woodgrain plastic ->', out)
