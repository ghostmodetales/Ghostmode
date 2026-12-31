"""EP02 "The Count": first 10 s demo (owner brief 2026-12-30, Phase 11 step 7). Lines L01-L04 of the narration.
Environment and lighting are the APPROVED Test C (game look, night) from itt/lookdev/scene.py, reused unchanged and
extended with houses across the street, a parked car and the counting displays. Characters are the SoftGB rig
(private, see itt/softgb/README.md) with our own hair/decals/clothes.

  SOFTGB_DIR=... python demo10.py -- --stills 1.5,4,6.4,9 --pct 50 --spp 8 --out st
  SOFTGB_DIR=... python demo10.py -- --start 1 --end 312 --out frames
"""
import sys, os, math, json, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
os.environ['LOOK'] = os.environ.get('EP_LOOK', 'C'); os.environ['LOOKDEV_ENV_ONLY'] = '1'
_argv = sys.argv[:]
try:
    runpy.run_path(os.path.join(HERE, '..', 'lookdev', 'scene.py'), run_name='__main__')
except SystemExit:
    pass
sys.argv = _argv
import bpy, hz, softgb as G, ashwood as A
from mathutils import Vector
R = math.radians
D = bpy.data
o = hz.cli()
sc = bpy.context.scene
TEX = os.environ.get('SG_TEX', '/home/user/softgb_private/tex')
TM = {l['key']: l for l in json.load(open(os.path.join(HERE, 'vo', 'timing.json')))['lines']}
def t_(k, frac=0.0):
    return TM[k]['start'] + frac * TM[k]['dur']
END = hz.T(t_('L05') - 0.02)

# ---------------------------------------------------------------- town additions (across the street, a car)
for tag, x, wc, rc, dc in (('x1', -7.0, (0.95, 0.62, 0.55), (0.2, 0.2, 0.24), (0.15, 0.35, 0.2)),
                          ('x2', 6.5, (0.6, 0.85, 0.62), (0.3, 0.12, 0.1), (0.75, 0.7, 0.2))):
    with A.Set(tag, (x, -6.2, 0)) as s_:
        A.house(tag, wall_c=wc, roof_c=rc, door_c=dc, night=True, lit=('DL', 'R'), porch_lamp=True)
        A.house_details(tag)
        A.bush(tag + 'b', (-4.0, 5.9, 0), 0.6, flowers=(0.9, 0.8, 0.3), seed=3)
        A.hedge(tag + 'hg', (2.6, 5.6, 0.0), 4.0, col=(0.08, 0.3, 0.06))
    s_.root.rotation_euler = (0, 0, R(180))
for tag, x, y, rz, wc in (('x3', 19.5, -6.2, 180, (0.85, 0.8, 0.95)), ('x4', -20.0, -6.2, 180, (0.95, 0.9, 0.7)),
                          ('n3', 25.0, 0.5, 0, (0.95, 0.7, 0.75)), ('n4', -13.0, 0.5, 0, (0.7, 0.8, 0.95))):
    with A.Set(tag, (x, y, 0)) as s_:
        A.house(tag, wall_c=wc, roof_c=(0.25, 0.25, 0.3), door_c=(0.6, 0.12, 0.1), night=True, lit=('L', 'DR'), porch_lamp=True)
        A.house_details(tag)
    s_.root.rotation_euler = (0, 0, R(rz))
for i, x in enumerate((-17.0, -10.2, 15.6, 22.0)):
    A.bush('vb%d' % i, (x, 1.9, 0), 0.75, seed=11 + i)
    A.bush('fb%d' % i, (x + 3.0, -9.9, 0), 0.7, flowers=(0.95, 0.4, 0.5), seed=21 + i)
A.streetlight('sl3', x=22.0, y=-1.55, on=True, energy=520)
with A.Set('x0', (0, 0, 0)):                                  # far sidewalk strip for the houses across the street
    hz.cube('farlawn', (0, -11.6, 0.04), (70, 6.0, 0.08), D.materials['ylawn'])


def car(tag, loc, col, rot_z=0.0):
    with A.Set(tag, loc) as s_:
        body = hz.mat(tag + 'paint', col, 0.35, spec=0.6)
        hz.cube(tag + 'body', (0, 0, 0.62), (3.9, 1.72, 0.62), body, bevel=0.12)
        hz.cube(tag + 'cab', (-0.2, 0, 1.18), (2.1, 1.52, 0.6), body, bevel=0.1)
        gl = hz.mat(tag + 'glass', (0.05, 0.07, 0.1), 0.15, spec=0.8)
        hz.cube(tag + 'gF', (0.86, 0, 1.18), (0.04, 1.36, 0.46), gl)
        hz.cube(tag + 'gS', (-0.2, 0, 1.18), (1.9, 1.54, 0.42), gl)
        tyre = hz.mat(tag + 'tyre', (0.03, 0.03, 0.03), 0.8)
        rim = hz.mat(tag + 'rim', (0.7, 0.7, 0.72), 0.3, metal=0.8)
        for x in (-1.25, 1.25):
            for y in (-0.82, 0.82):
                hz.cyl(tag + 'w%g%g' % (x, y), (x, y, 0.36), 0.36, 0.26, tyre, 24, rot=(R(90), 0, 0))
                hz.cyl(tag + 'r%g%g' % (x, y), (x, y * 1.02, 0.36), 0.2, 0.25, rim, 16, rot=(R(90), 0, 0))
        hl = hz.mat_emit(tag + 'hl', (1, 0.95, 0.8), 0.0)
        for y in (-0.6, 0.6):
            hz.cube(tag + 'h%g' % y, (1.96, y, 0.72), (0.04, 0.3, 0.14), hl)
            hz.cube(tag + 't%g' % y, (-1.96, y, 0.72), (0.04, 0.3, 0.14), hz.mat_emit(tag + 'tl', (0.9, 0.05, 0.03), 2.0))
    s_.root.rotation_euler = (0, 0, rot_z)


car('car1', (1.8, -6.4, 0.0), (0.65, 0.1, 0.08))
car('car2', (-14.0, -6.4, 0.0), (0.12, 0.3, 0.62))

# ---------------------------------------------------------------- the counting display (7 segments, green)
SEG = {'a': (0, 1), 'b': (1, 0.5), 'c': (1, -0.5), 'd': (0, -1), 'e': (-1, -0.5), 'f': (-1, 0.5), 'g': (0, 0)}
DIG = {0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg'}
DISPLAYS = {}


def display(tag, pole_xy, z=1.5, h=0.34, face=1):
    x, y = pole_xy
    if face < 0:                                   # street-facing copy: build +Y-facing, then spin 180 about the pole
        before = set(D.objects)
        segs = display(tag, pole_xy, z, h, 1)
        piv = D.objects.new(tag + 'piv', None); hz.link(piv); piv.location = (x, y, 0)
        for ob in set(D.objects) - before - {piv}:
            if ob.parent is None:
                ob.parent = piv; ob.location = ob.location - Vector((x, y, 0))
        piv.rotation_euler = (0, 0, R(180))
        return segs
    box = hz.mat(tag + 'box', (0.04, 0.045, 0.05), 0.5)
    hz.cube(tag + 'box', (x, y + 0.11, z), (h * 0.85, 0.08, h * 1.35), box, bevel=0.015)
    hz.cube(tag + 'bez', (x, y + 0.152, z), (h * 0.72, 0.004, h * 1.2), hz.mat(tag + 'bz', (0.0, 0.02, 0.0), 0.3))
    on = hz.mat_emit(tag + 'on', (0.25, 1.0, 0.4), 26.0)
    off = hz.mat(tag + 'off', (0.02, 0.06, 0.03), 0.4)
    s = h * 0.24; segs = {}
    for k, (sx, sy) in SEG.items():
        vert = k in 'bcef'
        size = (0.028 * h / 0.34, 0.006, s * 1.6) if vert else (s * 1.6, 0.006, 0.028 * h / 0.34)
        # the face points +Y, so the viewer's right is world -X: mirror the segment x
        loc = (x - sx * s * (0.95 if vert else 1.0), y + 0.158, z + sy * s * 1.9)
        segs[k] = (hz.cube(tag + 's' + k, loc, size, on), hz.cube(tag + 'o' + k, (loc[0], loc[1] - 0.003, loc[2]), (size[0], 0.004, size[2]), off))
    glow = hz.light('POINT', tag + 'glow', (x, y + 0.45, z), 6.0, (0.3, 1.0, 0.45), size=0.15)
    DISPLAYS[tag] = segs
    return segs


def set_digit(tag, f, n):
    for k, (lit, _) in DISPLAYS[tag].items():
        lit.hide_render = k not in DIG[n]
        lit.keyframe_insert('hide_render', frame=f)


display('dA', (-6.4, -1.55), z=1.5)
display('dB', (9.5, -1.55), z=1.5)
display('dC', (22.0, -1.55), z=1.5)
display('dB2', (9.5, -1.55), z=1.5, face=-1)
set_digit('dA', 1, 2); set_digit('dB', 1, 2); set_digit('dC', 1, 0); set_digit('dB2', 1, 2)

# ---------------------------------------------------------------- the one nobody can see (casts a shadow only)
shm = hz.mat('unseen', (0.02, 0.02, 0.02), 1.0)
unseen = [hz.cube('unseen_body', (-6.45, -0.95, 1.05), (0.38, 0.22, 1.9), shm),
          hz.sphere('unseen_head', (-6.45, -0.95, 2.18), 0.17, shm, scale=(1, 1, 1.25)),
          hz.cube('unseen_armL', (-6.69, -0.95, 1.05), (0.09, 0.09, 1.35), shm),
          hz.cube('unseen_armR', (-6.21, -0.95, 1.05), (0.09, 0.09, 1.35), shm)]
for u in unseen:
    u.visible_camera = False; u.visible_diffuse = False; u.visible_glossy = False
    u.visible_transmission = False; u.visible_volume_scatter = False

hz.light('SPOT', 'slA_boost', (-5.25, -1.55, 4.9), 1500, (1, 0.66, 0.36), spot=80, blend=0.25, shadow_soft=0.03)
# ---------------------------------------------------------------- cast
lily = G.spawn('lily', 'kid', TEX, loc=(-5.85, -0.8, 0.14), rot_z=R(-8))
pell = G.spawn('pell', 'pell', TEX, loc=(10.5, -0.75, 0.14), rot_z=R(192))
mom = G.spawn('mom', 'mom', TEX, loc=(6.0, -0.15, 0.14), rot_z=R(90))
for c in (lily, pell, mom):
    G.contact_shadow(c)
F = hz.T
f_L01, f_L02, f_L03, f_L04 = F(0), F(t_('L02') - 0.08), F(t_('L03') - 0.08), F(t_('L04') - 0.08)

# Lily: frozen, slowly turns her head toward the space at her left; fear builds
G.faces(lily, TEX, [(1, 'uneasy'), (F(1.55), 'blink'), (F(1.65), 'uneasy'), (F(2.1), 'scared'),
                    (f_L04, 'terrified'), (F(9.0), 'blink'), (F(9.1), 'terrified')])
G.key(lily, 1, Head=(0, -6, 0), Upperarm_L=(14, 0, 2), Upperarm_R=(14, 0, -2), Uppertorso=(0, 0, 0))
G.key(lily, F(1.2), Head=(0, -8, 0))
G.key(lily, F(2.7), Head=(-4, -38, 3), Uppertorso=(0, -6, 0))       # eyes slide toward the empty space
G.key(lily, f_L04, Head=(-4, -40, 3), Upperarm_L=(16, 0, 2), Upperarm_R=(16, 0, -2))
G.key(lily, F(8.6), Head=(2, -4, 0), Upperarm_L=(18, 0, 2), Upperarm_R=(18, 0, -2), Uppertorso=(-3, 0, 0))
G.key(lily, END, Head=(3, 2, -1), Upperarm_L=(20, 0, 2), Upperarm_R=(20, 0, -2))

# Mr. Pell: frozen under the far lamp, trembling
G.faces(pell, TEX, [(1, 'scared'), (F(6.0), 'terrified')])
for i, f in enumerate(range(1, END + 1, 3)):
    G.key(pell, f, interp='LINEAR', Head=(2 + (i % 2) * 1.5, -20 + (i % 2) * 2.0, 0),
          Upperarm_L=(8, 0, 4 + (i % 2)), Upperarm_R=(8, 0, -4 - (i % 2)))

# Mom: walks home along the sidewalk, wide berth around Pell's lamp
G.faces(mom, TEX, [(1, 'uneasy'), (F(6.2), 'scared')])
G.walk(mom, f_L03 - 10, END, (8.6, 0.75, 0.16), (4.4, 0.75, 0.16), step=9)
G.key(mom, f_L03 - 10, Head=(0, -30, 0)); G.key(mom, F(6.6), Head=(0, -45, 0))

# ---------------------------------------------------------------- camera: one shot per line (S1 MCU, S2 insert, S3 high wide, S4 low)
cam = D.objects.new('cam', D.cameras.new('cam')); hz.link(cam); sc.camera = cam
cam.data.dof.use_dof = False
SHOTS = [  # (f0, f1, pos0, target0, pos1, target1, lens, roll)
    (1, f_L02 - 1, (-5.55, 1.05, 1.32), (-6.05, -0.9, 1.22), (-5.62, 0.62, 1.30), (-6.08, -0.9, 1.22), 38, 0.0),
    (f_L02, f_L03 - 1, (-6.22, -0.62, 1.56), (-6.4, -1.45, 1.5), (-6.28, -0.86, 1.53), (-6.4, -1.45, 1.5), 42, 2.0),
    (f_L03, f_L04 - 1, (9.0, -3.9, 1.05), (10.05, -0.9, 1.35), (9.15, -3.45, 1.0), (10.1, -0.9, 1.35), 30, -2.0),
    (f_L04, END, (-7.05, 1.0, 0.42), (-6.2, -0.9, 0.95), (-6.95, 0.8, 0.46), (-6.15, -0.95, 1.05), 22, 3.0),
]
cam.rotation_mode = 'QUATERNION'                     # quaternion keys: Euler keys flipped the S4 camera mid-shot
prev = None
for f0, f1, p0, t0, p1, t1, lens, roll in SHOTS:
    for f, p, t in ((f0, p0, t0), (f1, p1, t1)):
        cam.location = Vector(p)
        q = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y')
        from mathutils import Quaternion
        q = q @ Quaternion((0, 0, 1), R(roll))
        if prev is not None and prev.dot(q) < 0:
            q.negate()
        prev = q.copy(); cam.rotation_quaternion = q
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
        cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)
for ad in (cam.animation_data, cam.data.animation_data):
    for fc in hz._fcurves(ad.action):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
print('END', END, 'cuts', [s[0] for s in SHOTS])
if o.get("dbg"):
    for f in (228, 271, 311):
        sc.frame_set(f); print("CAM", f, [round(x,2) for x in cam.matrix_world.translation], [round(x,2) for x in (cam.matrix_world.to_3x3() @ Vector((0,0,-1)))])
    sys.exit(0)
hz.run(o, END)
