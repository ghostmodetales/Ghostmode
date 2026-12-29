"""ASHWOOD FILE 01 — "Every year, he's closer" (psychological horror, ~19 s, 1080x1920, 30 fps)
Every year Dad photographs the house from the street; every year a faceless man is in it, closer.
Dad stopped. This morning a new photo hung in the hallway: Dad on the lawn, taken from INSIDE.
POV turns around: empty hallway... a flash charges in the dark... FLASH: he's right in front of the lens.
Render:  python scene.py -- --start 1 --end 576 --out frames   |   stills:  -- --stills 0.5,3,10 --pct 50 --spp 16
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
import bpy
import hz
from hz import T
R = math.radians
A = os.path.join(HERE, 'assets')
o = hz.cli()
sc = hz.new_scene(spp=o['spp'] or 28, look='AgX - Medium High Contrast', exposure=0.9)
hz.world_color((0.002, 0.002, 0.004), 1)

# ---------------------------------------------------------------- timeline (seconds; VO from episode.json)
S = dict(hook=0.0, hall=2.5, p1=4.5, p2=5.75, p3=7.0, row=8.25, walk=9.75, p5=11.75, turn=14.5, wait=16.6, flash=17.7, black=18.15, end=19.2)
END = T(S['end'])

# ---------------------------------------------------------------- the hallway (x -0.75..0.75, y -2..9.2, z 0..2.6)
W, L0, L1, H = 0.75, -2.2, 9.2, 2.6
wp = hz.mat_wallpaper('wallpaper', (0.30, 0.12, 0.10), (0.14, 0.05, 0.045), 7.5, 0.75)   # oxblood damask, stained
wains = hz.mat_wood('wains', (0.13, 0.07, 0.035), (0.05, 0.025, 0.012), plank=3, rough=0.5, axis='Y')
floor = hz.mat_wood('floor', (0.19, 0.1, 0.05), (0.07, 0.035, 0.016), plank=5, rough=0.38, axis='Y')
ceil = hz.mat_plaster('ceil', (0.42, 0.4, 0.36), 0.9, 0.6, 3)
trim = hz.mat('trimW', (0.36, 0.3, 0.24), 0.45, coat=0.3)
brass = hz.mat('brass', (0.75, 0.52, 0.22), 0.28, metal=1.0)
Lh = L1 - L0
hz.cube('floor', (0, (L0 + L1) / 2, -0.02), (2 * W + 0.2, Lh, 0.04), floor)
hz.cube('ceiling', (0, (L0 + L1) / 2, H + 0.02), (2 * W + 0.2, Lh, 0.04), ceil)
for sx in (-1, 1):
    x = sx * (W + 0.02)
    hz.cube('wall%d' % sx, (x, (L0 + L1) / 2, H / 2 + 0.47), (0.04, Lh, H - 0.94), wp)
    hz.cube('wains%d' % sx, (sx * (W + 0.01), (L0 + L1) / 2, 0.47), (0.05, Lh, 0.94), wains)
    hz.cube('rail%d' % sx, (sx * (W - 0.015), (L0 + L1) / 2, 0.95), (0.05, Lh, 0.06), trim, bevel=0.01)
    hz.cube('base%d' % sx, (sx * (W - 0.01), (L0 + L1) / 2, 0.07), (0.04, Lh, 0.14), trim, bevel=0.005)
    hz.cube('crown%d' % sx, (sx * (W - 0.02), (L0 + L1) / 2, H - 0.05), (0.07, Lh, 0.1), trim, bevel=0.01)
    for i in range(10):    # wainscot panel rails
        hz.cube('wpan%d_%d' % (sx, i), (sx * (W - 0.008), L0 + 0.6 + i * 1.15, 0.5), (0.03, 0.05, 0.8), trim)
# runner carpet with a border
car = hz.mat_carpet('runner', (0.2, 0.035, 0.04))
hz.cube('runner', (0, (L0 + L1) / 2 + 0.3, 0.004), (0.78, Lh - 1.4, 0.008), car)
hz.cube('runnerB', (0, (L0 + L1) / 2 + 0.3, 0.003), (0.86, Lh - 1.3, 0.006), hz.mat('runB', (0.45, 0.32, 0.1), 0.9))
# far end: a door left ajar onto darkness, cold light leaking through the gap
hz.cube('endwall', (0, L1, H / 2), (2 * W, 0.06, H), wp)
door = hz.mat('doorP', (0.12, 0.08, 0.06), 0.45, coat=0.3)
hz.cube('endvoid', (0.12, L1 + 0.4, 1.05), (0.95, 0.8, 2.1), hz.mat('void', (0.0005, 0.0005, 0.001), 1))
hz.cube('enddframe', (0.12, L1 - 0.03, 1.08), (1.08, 0.06, 2.2), trim)
ed = hz.cube('enddoor', (0.12 - 0.42, L1 + 0.05, 1.05), (0.9, 0.045, 2.08), door, bevel=0.01)
ed.rotation_euler.z = R(-24)
hz.light('AREA', 'coldleak', (0.45, L1 + 0.55, 1.2), 1.6, (0.45, 0.62, 1.0), 0.3, rot=(R(90), 0, R(180)))
# behind us (start): open archway to a dark stairwell
hz.cube('startwall', (0, L0, H / 2), (2 * W, 0.06, H), wp)
hz.cube('stairvoid', (0, L0 - 0.5, 1.1), (1.0, 1.0, 2.2), hz.mat('void2', (0.0004, 0.0004, 0.0008), 1))
hz.cube('archT', (0, L0 + 0.03, 2.22), (1.15, 0.08, 0.1), trim)
for sx in (-1, 1):
    hz.cube('archS%d' % sx, (sx * 0.55, L0 + 0.03, 1.1), (0.08, 0.08, 2.22), trim)
# side doors (closed), knobs, switch plates, an outlet
for (dy, dx) in ((3.0, 1), (6.4, 1), (0.6, -1)):
    hz.cube('sdoor%g' % dy, (dx * (W - 0.005), dy, 1.04), (0.04, 0.86, 2.06), door, bevel=0.01)
    hz.cube('sdframe%g' % dy, (dx * (W - 0.01), dy, 1.08), (0.03, 0.98, 2.18), trim)
    hz.sphere('knob%g' % dy, (dx * (W - 0.05), dy - 0.33 * dx, 1.0), 0.028, brass)
    for p in range(2):
        hz.cube('dpanel%g_%d' % (dy, p), (dx * (W - 0.03), dy, 0.6 + p * 0.85), (0.015, 0.6, 0.62), door, bevel=0.01)
hz.cube('switch', (W - 0.01, 1.35, 1.25), (0.012, 0.08, 0.12), hz.mat('ivory', (0.78, 0.74, 0.64), 0.4))
# console table with keys, a bowl, and the Ghostmode plush (easter egg)
hz.cube('console', (W - 0.2, 1.45, 0.82), (0.34, 0.9, 0.04), hz.mat_wood('consoleW', plank=8), bevel=0.01)
for (ly) in (1.05, 1.85):
    for lx in (W - 0.33, W - 0.07):
        hz.cyl('cleg%g%g' % (ly, lx), (lx, ly, 0.4), 0.018, 0.8, trim, 10)
hz.cyl('bowl', (W - 0.2, 1.25, 0.87), 0.09, 0.05, hz.mat('bowlM', (0.12, 0.2, 0.22), 0.2, coat=1), 32)
hz.cube('keys', (W - 0.2, 1.27, 0.9), (0.06, 0.02, 0.01), brass)
hz.ghost_mascot('plush', (W - 0.2, 1.7, 0.84), 0.2, rot_z=R(-120))
# a coat on a hook by the stairwell
hz.cyl('hook', (-W + 0.03, -1.2, 1.8), 0.012, 0.08, brass, 8, rot=(0, R(90), 0))
coat = hz.figure('coat', (-W + 0.2, -1.2, 0.55), 1.3, hz.mat('coatM', (0.16, 0.14, 0.12), 0.9), build=0.85)
for c in coat.children:
    if 'head' in c.name or 'neck' in c.name or 'hand' in c.name:
        c.hide_render = True
coat.rotation_euler = (0, R(-8), R(90))

# ---------------------------------------------------------------- the photos on the left wall
frame_m = hz.mat('frameM', (0.05, 0.03, 0.02), 0.35, coat=0.6)
PY = {1: 1.7, 2: 2.9, 3: 4.1, 4: 5.3, 5: 7.65}
PZ = 1.58
for n in range(1, 6):
    img = os.path.join(A, 'photo_%d.png' % n)
    w_, h_ = (0.42, 0.323)
    pic = hz.frame_picture('photo%d' % n, (-W + 0.035, PY[n], PZ + (0.03 if n == 5 else 0)), w_, h_, hz.mat_image('img%d' % n, img, 0.3),
                           frame_m, facing='+X', tilt=R(-3) if n == 5 else 0.0)
# brass picture lights above every frame: each photo sits in its own warm pool of light
for n in range(1, 6):
    zz = PZ + 0.26 + (0.03 if n == 5 else 0)
    hz.cyl('plbar%d' % n, (-W + 0.11, PY[n], zz), 0.018, 0.3, brass, 16, rot=(R(90), 0, 0))
    hz.cyl('plarm%d' % n, (-W + 0.06, PY[n], zz + 0.02), 0.008, 0.1, brass, 8, rot=(0, R(70), 0))
    pl = hz.light('AREA', 'plight%d' % n, (-W + 0.13, PY[n], zz - 0.02), 1.5, (1.0, 0.7, 0.42), 0.3, rot=(0, R(-28), 0))
    pl.data.shape = 'RECTANGLE'; pl.data.size = 0.3; pl.data.size_y = 0.04
    pl.rotation_euler = (0, R(-35), R(90))
# lighter rectangles where older photos used to hang (sun-faded wallpaper)
for y in (6.5,):
    hz.cube('ghostmark', (-W + 0.001, y, PZ), (0.003, 0.46, 0.36), hz.mat('faded', (0.4, 0.2, 0.17), 0.8))

# ---------------------------------------------------------------- light: brass sconces (amber), haze, dust
sconces = []
for i, sy in enumerate((0.15, 2.3, 4.7, 7.0)):
    sxw = W - 0.03
    hz.cube('scPlate%d' % i, (sxw, sy, 1.9), (0.02, 0.1, 0.16), brass, bevel=0.005)
    hz.cyl('scArm%d' % i, (sxw - 0.07, sy, 1.9), 0.01, 0.14, brass, 8, rot=(0, R(90), 0))
    shade_m = hz.mat('shade%d' % i, (1.0, 0.75, 0.45), 0.5, emit=(1.0, 0.55, 0.22), emit_str=6.0, transmission=0.3)
    sh = hz.cyl('scShade%d' % i, (sxw - 0.14, sy, 1.95), 0.07, 0.15, shade_m, 24)
    lt = hz.light('POINT', 'sc%d' % i, (sxw - 0.14, sy, 1.94), 26, (1.0, 0.56, 0.24), 0.05)
    sconces.append((lt, shade_m))
hz.light('AREA', 'ceilbounce', (0, 3.5, H - 0.05), 4, (1.0, 0.6, 0.35), 3.0, rot=(0, 0, 0))
hz.fog_box('haze', (0, (L0 + L1) / 2, H / 2), (2 * W - 0.02, Lh - 0.1, H - 0.02), density=0.05, color=(0.95, 0.85, 0.75),
           anisotropy=0.45, noise=0.5, noise_scale=1.2)
hz.dust('dust', (0, 3.5, 1.5), (1.3, 9, 2.2), count=220, seed=11)
# sconce 3 (far end) is dying: an irregular flicker, deterministic
rng = random.Random(5)
lt3, sh3 = sconces[3]
f = 1
while f < END:
    on = rng.random() > 0.16
    e = 26 * (0.75 + rng.random() * 0.25) if on else 1.2
    hz.key_energy(lt3, f, e)
    _b = sh3.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    _b.default_value = 6.0 * e / 26
    _b.keyframe_insert('default_value', frame=f)
    f += rng.randint(2, 9)

# ---------------------------------------------------------------- the Visitor (only exists in the flash)
vskin = hz.mat_plaster('vskin', (0.5, 0.5, 0.49), 0.5, 0.25, 22)      # grey, faintly pitted skin
hz._bsdf(vskin).inputs['Subsurface Weight'].default_value = 0.25
vis = hz.figure('visitor', (0.02, -0.05, 0), 2.3, hz.mat('vcoat', (0.01, 0.01, 0.012), 0.9),
                vskin, build=0.8, tall=1.28, m_pants=hz.mat('vp', (0.005, 0.005, 0.006), 0.9))
vis.rotation_euler = (0, 0, R(180))
vh = bpy.data.objects[vis['head']]
vh.rotation_euler = (R(18), R(14), 0)     # bent down toward the lens, tilted
col = hz.cyl('vcollar', (0, 0, 0), 0.07, 0.22, bpy.data.materials['vcoat'], 24)
col.location = (vh.location.x, vh.location.y, vh.location.z - 0.21); col.parent = vis
# swap the smooth egg for the sculpted almost-face (same place, same tilt)
uh = hz.uncanny_head('vface', vh.location.copy(), 0.13, vskin, smile=1.0)
uh.parent = vis
uh.rotation_euler = (R(22), R(16), R(-6))
bpy.data.objects.remove(vh)
for nm in ('visitor_neck',):
    if nm in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[nm])
for c in [vis] + list(vis.children):
    hz.key_hide(c, 1, True)
    hz.key_hide(c, T(S['flash']), False)
    hz.key_hide(c, T(S['black']), True)
# the flash: a huge on-camera burst; sconces die with it
flash = hz.light('AREA', 'flash', (0.08, 0.98, 1.66), 0, (1, 0.98, 0.95), 0.12, rot=(R(-90), 0, 0))
F = T(S['flash'])
for f_, e in ((1, 0), (F - 1, 0), (F, 2.2), (F + 2, 1.1), (F + 5, 0)):
    hz.key_energy(flash, f_, e)
for i, (lt, shm) in enumerate(sconces):
    if i != 3:
        hz.key_energy(lt, 1, 26)
    hz.key_energy(lt, F + 4, 0)
    s_ = shm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    s_.default_value = 6.0
    s_.keyframe_insert('default_value', frame=F + 3)
    s_.default_value = 0.0
    s_.keyframe_insert('default_value', frame=F + 4)

# ---------------------------------------------------------------- camera
cam = hz.Cam(lens=35, dof=True, fstop=2.4, shake=0.0035)
EYE = 1.6


def photo_insert(n, t0, t1, push=0.12, side=0.0, lens=40):
    y = PY[n]
    z = PZ + (0.03 if n == 5 else 0)
    p0 = (-W + 0.95 + side * 0.1, y + side, z + 0.03)
    p1 = (-W + 0.95 - push * 1.4, y + side * 0.7, z)
    cam.shot(T(t0), T(t1) - 1, p0, p1, (-W, y, z), (-W, y, z), lens, lens + 6)


# 0  HOOK: photo 4 (he's on the lawn, facing us) — already pushing in on frame 0
photo_insert(4, S['hook'], S['hall'], push=0.16, side=0.04, lens=42)
# 1  the hallway: slow dolly forward, low, looking down the corridor toward the dying sconce
cam.shot(T(S['hall']), T(S['p1']) - 1, (0.18, -0.9, 1.35), (0.12, 0.2, 1.42), (-0.1, 8.5, 1.45), (-0.15, 8.5, 1.5), 24, 24)
photo_insert(1, S['p1'], S['p2'], 0.1, -0.03)
photo_insert(2, S['p2'], S['p3'], 0.1, 0.03)
photo_insert(3, S['p3'], S['row'], 0.12, -0.02)
# 5  the row of photos, raking angle, tracking past them toward the empty end
cam.shot(T(S['row']), T(S['walk']) - 1, (0.5, 0.6, 1.62), (0.45, 2.4, 1.6), (-W, 4.6, 1.55), (-W, 6.6, 1.55), 30, 30)
# 6  POV walk: to the far end, the new frame comes into view (slightly crooked)
cam.shot(T(S['walk']), T(S['p5']) - 1, (0.05, 3.6, EYE), (-0.05, 6.4, EYE - 0.03), (-0.3, 8.6, 1.5), (-W, 7.65, 1.6), 26, 30)
# 7  the new photo: Dad, from inside. Slow push.
photo_insert(5, S['p5'], S['turn'], 0.16, 0.0, 42)
# 8  turn around (POV): the target swings 180 degrees behind us — the empty hallway, the dark stairwell
f0, f1 = T(S['turn']), T(S['wait'])
pos = (0.0, 7.1, EYE)
cam.hold(f0 - 1)
th0 = math.degrees(math.atan2(PY[5] - pos[1], -W - pos[0]))      # looking at the new photo (~144 deg)
for k in range(5):                                                  # swing counter-clockwise to 270 deg (down the hall)
    fr = f0 + int((f1 - f0) * k / 4)
    th = R(th0 + (270 - th0) * k / 4)
    cam.at(fr, pos, (pos[0] + 2.0 * math.cos(th), pos[1] + 2.0 * math.sin(th), EYE - 0.05 * k / 4), 30 - k * 0.5)
# 9  the wait: hold on the dark end (slow creep forward), the flash charges
cam.shot(T(S['wait']), T(S['flash']) - 1, (0.0, 7.0, EYE), (0.0, 6.9, EYE), (0.0, -2.5, 1.35), (0.0, -2.5, 1.32), 28, 30)
# 10 FLASH: he is right in front of the lens, bent down to it
cam.shot(T(S['flash']), T(S['end']), (0.0, 0.98, 1.56), (0.0, 0.96, 1.56), (0.0, 0.42, 1.66), (0.0, 0.42, 1.66), 26, 26)
vis.location = (0.0, 0.42, -1.0)
cam.set_shake(0.0035)

hz.run(o, END)
