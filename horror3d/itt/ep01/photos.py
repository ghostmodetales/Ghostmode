"""EP01 'The Guest' (R6 cast, v2): renders the in-story photographs (stills) -> assets/ph_<key>_raw.png. Then photos_post.py ages them.
(The v1 Folk-rig version is kept as photos_v1_folk.py.)
Run: python photos.py -- --only bd8,bd9 --spp 48"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
import bpy, hz, r6, ashwood as A
R = math.radians
o = hz.cli()
OUT = os.path.join(HERE, 'assets')
ONLY = (o.get('only') or 'bd8,bd9,bd10,bd11,bd12,y1987,wed,school,final,final_cu').split(',')   # 'sleep' = the approved demo polaroid
SPP = o['spp'] or 48
KID_AGE = {8: 0.8, 9: 0.85, 10: 0.9, 11: 0.95, 12: 1.0}
GUEST_AT = {8: ((-5.6, 8.0, 0), R(195)), 9: ((-4.5, 6.6, 0), R(192)), 10: ((-2.0, 2.7, 0), R(186)), 11: ((-0.95, 4.2, 0.08), R(182))}


def porch(day=True, wall=(0.28, 0.42, 0.4), door=(0.5, 0.06, 0.04), tag='h'):
    A.sky_world((0.25, 0.45, 0.85), (0.95, 0.75, 0.55), 1.0)
    with A.Set('porch'):
        A.house(tag, wall_c=wall, door_c=door)
        A.yard('y')
        A.streetlight('sl', -5.5, -1.6, False)
    hz.light('SUN', 'sun', (0, 0, 10), 3.2, (1, 0.82, 0.62), rot=(R(55), 0, R(-35)))


def shoot(key, cam, look, lens=30, res=(1200, 900), flash=0.0):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    c = hz.Cam(lens=lens)
    c.cut(1, cam, look)
    if flash:
        hz.light('AREA', 'flash', cam, flash, (1, 1, 1), 0.15, rot=(0, 0, 0))
        hz.point_at(D['flash'], look) if False else None
    sc.cycles.samples = SPP
    sc.frame_set(1)
    sc.render.filepath = os.path.join(OUT, 'ph_%s_raw.png' % key)
    bpy.ops.render.render(write_still=True)


D = bpy.data
V = 'R6C'
def kid_with_boo(name, loc, scale=1.0, expr='smile', rz=0.0, **ov):
    k = r6.Avatar(name, 'kid', loc, rz, variant=V, **ov)
    k.arm.scale = (scale,) * 3
    b = hz.ghost_mascot(name + '_boo', (0, 0, 0), 0.3)
    k.hug(b, 1)
    k.face(1, expr)
    return k

for key in ONLY:
    hz.new_scene(spp=SPP, look='AgX - Punchy', exposure=0.1)
    if key.startswith('bd'):
        age = int(key[2:])
        porch()
        kid = kid_with_boo('kid', (0.0, 4.48, 0.25), KID_AGE[age] * 1.05, 'smile' if age != 11 else 'uneasy')
        kid.pose(1, head=(0, 0, 6 if age % 2 else -6))
        if age in GUEST_AT:
            loc, rz = GUEST_AT[age]
            g = r6.Avatar('guest', 'guest', loc, rz, variant=V)
            g.pose(1, head=(10, 0, 6 if age < 11 else 16), torso=(4, 0, 0))
            g.face(1, 'neutral')
        shoot(key, (0.15, -3.2, 1.45), (-0.4, 4.0, 1.5), 26)
    elif key in ('final', 'final_cu'):
        porch()
        mom = r6.Avatar('mom', 'mom', (-0.78, 4.6, 0.25), R(8), variant=V)
        dad = r6.Avatar('dad', 'dad', (0.82, 4.62, 0.25), R(-8), variant=V)
        kid = kid_with_boo('kid', (0.0, 4.3, 0.25), 1.0, 'blank')          # SHE HAS NO FACE
        mom.face(1, 'happy'); dad.face(1, 'smile')
        mom.reach(1, 'L', (-0.22, 4.3, 1.15)); dad.reach(1, 'R', (0.24, 4.32, 1.18))   # hands on her shoulders
        if key == 'final':
            shoot(key, (0.1, -2.2, 1.5), (0.0, 4.3, 1.4), 32)
        else:   # portrait crop on her (faceless) head for the ECU
            shoot(key, (0.1, -2.2, 1.5), (0.0, 4.3, 1.38 + 0.0), 230, res=(900, 1600))
    elif key == 'y1987':
        porch(wall=(0.55, 0.45, 0.3), door=(0.1, 0.2, 0.12), tag='o')
        mom = r6.Avatar('mom', 'mom', (-0.8, 4.6, 0.25), R(6), variant=V, tex='mom87', hair=(0.12, 0.06, 0.02), style='short')
        dad = r6.Avatar('dad', 'dad', (0.85, 4.6, 0.25), R(-6), variant=V, tex='dad87', hair=(0.3, 0.2, 0.1))
        girl = r6.Avatar('girl', 'kid', (0.0, 4.3, 0.25), 0, variant=V, tex='girl87', hair=(0.08, 0.05, 0.03))   # the 1987 daughter wore a blue hoodie too
        for f, e in ((mom, 'smile'), (dad, 'smile'), (girl, 'smile')):
            f.face(1, e)
        mom.reach(1, 'L', (-0.2, 4.3, 1.1)); dad.reach(1, 'R', (0.2, 4.3, 1.1))
        shoot(key, (0.1, -2.6, 1.45), (0.0, 4.3, 1.35), 32)
    elif key == 'wed':
        A.sky_world((0.3, 0.5, 0.9), (0.95, 0.85, 0.7), 1.1)
        with A.Set('wed'):
            A.yard('y', season='summer', fence_on=False)
        hz.light('SUN', 'sun', (0, 0, 10), 3.5, (1, 0.9, 0.75), rot=(R(50), 0, R(-25)))
        arch = hz.mat('arch', (0.95, 0.95, 0.92), 0.5)
        for sx in (-1, 1):
            hz.cyl('ap%d' % sx, (sx * 1.0, 3.2, 1.2), 0.05, 2.4, arch, 12)
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.05, location=(0, 3.2, 2.4), rotation=(R(90), 0, 0))
        bpy.context.object.data.materials.append(arch)
        flw = hz.mat('flw', (0.95, 0.4, 0.55), 0.6)
        for i in range(16):
            a = R(i * 180 / 15)
            hz.sphere('fl%d' % i, (math.cos(a) * 1.0, 3.12, 2.4 + math.sin(a) * 1.0), 0.09, flw)
        bride = r6.Avatar('bride', 'mom', (-0.38, 3.0, 0), R(10), variant=V, tex='bride', hair=(0.25, 0.12, 0.04))
        groom = r6.Avatar('groom', 'dad', (0.42, 3.0, 0), R(-10), variant=V, tex='groom')
        bride.face(1, 'happy'); groom.face(1, 'smile')
        bride.reach(1, 'L', (0.1, 2.9, 1.0)); groom.reach(1, 'R', (-0.05, 2.9, 1.0))
        g = r6.Avatar('guest', 'guest', (4.2, 13.5, 0), R(190), variant=V); g.pose(1, head=(8, 0, 10))
        shoot(key, (0.2, -3.5, 1.5), (0.4, 4, 1.7), 32)
    elif key == 'school':
        A.sky_world((0.3, 0.5, 0.9), (0.8, 0.8, 0.8), 0.6)
        bd = hz.mat_plaster('backdrop', (0.12, 0.3, 0.6), 0.9, 0.8, 3)
        hz.cube('backdrop', (0, 4.0, 1.8), (6.0, 0.1, 3.6), bd)
        hz.plane('floor', (0, 0, 0), (20, 20), hz.mat_wood('fl', (0.5, 0.35, 0.18), (0.3, 0.2, 0.1), plank=6))
        hz.cube('riser', (0, 3.15, 0.175), (4.6, 0.8, 0.35), hz.mat('bm', (0.35, 0.22, 0.12), 0.6), bevel=0.02)
        cols = [(0.6, 0.1, 0.1), (0.1, 0.45, 0.2), (0.85, 0.6, 0.1), (0.4, 0.15, 0.5), (0.1, 0.4, 0.6), (0.7, 0.3, 0.1)]
        hairs = ['tuft', 'bob', 'short', 'bun', 'bob', 'tuft']
        k = 0
        for row, (y, z) in enumerate(((3.15, 0.35), (2.3, 0.0))):
            for j in range(4 if row == 0 else 5):
                x = (j - (1.5 if row == 0 else 2)) * 0.75
                st = {'tuft': 'short', 'bob': 'bob', 'short': 'short', 'bun': 'bun'}[hairs[k % 6]]
                f = r6.Avatar('s%d%d' % (row, j), 'kid', (x, y, z), R((j - 2) * 3), variant=V, tex='s%d' % (k % 6), style=st,
                              hair=(0.1 + 0.08 * (k % 3), 0.06, 0.03), skin=((0.86, 0.56, 0.36), (0.62, 0.38, 0.22), (0.9, 0.66, 0.5))[k % 3])
                f.arm.scale = (0.95, 0.95, 0.95)
                f.face(1, ['smile', 'happy', 'neutral'][k % 3])
                k += 1
        g = r6.Avatar('guest', 'guest', (3.3, 3.85, 0), R(185), variant=V); g.pose(1, head=(6, 0, 12))      # half behind the backdrop edge
        hz.light('AREA', 'key', (-1.5, -2.5, 3.0), 900, (1, 0.95, 0.9), 2.0, rot=(R(55), 0, R(-25)))
        hz.light('AREA', 'fill', (2.5, -2.0, 2.0), 300, (0.9, 0.95, 1.0), 2.0, rot=(R(60), 0, R(40)))
        shoot(key, (0.0, -4.2, 1.4), (0.2, 3, 1.25), 30)
    print('PHOTO', key, 'done')
