"""EP01 'The Guest': renders the in-story photographs (stills) -> assets/ph_<key>_raw.png. Then photos_post.py ages them.
Run: python photos.py -- --only bd8,bd9 --spp 48"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
import bpy, hz, folk, ashwood as A
R = math.radians
o = hz.cli()
OUT = os.path.join(HERE, 'assets')
ONLY = (o.get('only') or 'bd8,bd9,bd10,bd11,bd12,y1987,wed,school,sleep,final,final_cu').split(',')
SPP = o['spp'] or 48
KID_AGE = {8: 0.8, 9: 0.85, 10: 0.9, 11: 0.95, 12: 1.0}
GUEST_AT = {8: ((-5.6, 8.0, 0), R(195)), 9: ((-4.1, 3.2, 0), R(192)), 10: ((-1.75, 1.3, 0), R(186)), 11: ((-1.3, 4.05, 0.08), R(182))}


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
for key in ONLY:
    hz.new_scene(spp=SPP, look='AgX - Punchy', exposure=0.1)
    if key.startswith('bd'):
        age = int(key[2:])
        porch()
        kid = folk.Folk('kid', 'kid', (0.0, 4.48, 0.25), 0)
        kid.root.scale = [KID_AGE[age]] * 3
        kid.face(0, 'smile' if age < 11 else ('worried' if age == 11 else 'smile'))
        kid.pose(0, neck=(0, 0, 6 if age % 2 else -6))
        bz = 0.25 + 0.95 * KID_AGE[age]
        hz.ghost_mascot('boo', (0.0, 4.2, bz - 0.12 * KID_AGE[age]), 0.3 * KID_AGE[age])
        kid.reach(0, 'L', (-0.12 * KID_AGE[age], 4.2, bz), bend=60)
        kid.reach(0, 'R', (0.12 * KID_AGE[age], 4.2, bz), bend=60)
        if age in GUEST_AT:
            loc, rz = GUEST_AT[age]
            g = folk.guest('guest', loc, rz)
            g.pose(0, neck=(8, 0, 4 if age < 11 else 12))
        shoot(key, (0.15, -3.2, 1.45), (-0.4, 4.0, 1.6), 26)
    elif key in ('final', 'final_cu'):
        porch()
        mom = folk.Folk('mom', 'mom', (-0.75, 4.55, 0.25), R(8))
        dad = folk.Folk('dad', 'dad', (0.8, 4.6, 0.25), R(-8))
        kid = folk.Folk('kid', 'kid', (0.0, 4.25, 0.25), 0)
        bpy.data.objects['kid_faceshell'].hide_render = True       # SHE HAS NO FACE
        mom.face(0, 'happy'); dad.face(0, 'smile')
        hz.ghost_mascot('boo', (0.0, 3.97, 1.08), 0.3)
        kid.reach(0, 'L', (-0.12, 3.97, 1.2), bend=60); kid.reach(0, 'R', (0.12, 3.97, 1.2), bend=60)
        mom.reach(0, 'R', (-0.25, 4.3, 1.35), bend=40)
        dad.reach(0, 'L', (0.25, 4.3, 1.4), bend=40)
        if key == 'final':
            shoot(key, (0.1, -2.2, 1.5), (0.0, 4.3, 1.55), 32)
        else:   # portrait crop on her (faceless) head for the ECU
            shoot(key, (0.1, -2.2, 1.5), (0.0, 4.25, 1.38), 230, res=(900, 1600))
    elif key == 'y1987':
        porch(wall=(0.55, 0.45, 0.3), door=(0.1, 0.2, 0.12), tag='o')
        mom = folk.Folk('mom', 'mom', (-0.8, 4.6, 0.25), R(6), top=(0.4, 0.2, 0.35), hair=('short', (0.12, 0.06, 0.02)))
        dad = folk.Folk('dad', 'dad', (0.85, 4.6, 0.25), R(-6), top=(0.2, 0.25, 0.4), beard=None, hair=('tuft', (0.3, 0.2, 0.1)))
        girl = folk.Folk('girl', 'kid', (0.0, 4.3, 0.25), 0, top=(0.06, 0.2, 0.62))       # the 1987 daughter wore a blue hoodie too
        girl.root.scale = (0.92, 0.92, 0.92)
        for f, e in ((mom, 'smile'), (dad, 'smile'), (girl, 'smile')):
            f.face(0, e)
        shoot(key, (0.1, -2.6, 1.45), (0.0, 4.3, 1.5), 32)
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
        bride = folk.Folk('bride', 'mom', (-0.35, 3.0, 0), R(10), top=(0.95, 0.95, 0.93), pants=(0.95, 0.95, 0.93))
        groom = folk.Folk('groom', 'dad', (0.4, 3.0, 0), R(-10), top=(0.08, 0.08, 0.1), beard=None)
        bride.face(0, 'happy'); groom.face(0, 'smile')
        g = folk.guest('guest', (4.2, 13.5, 0), R(190))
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
                f = folk.Folk('s%d%d' % (row, j), 'kid', (x, y, z), R((j - 2) * 3), top=cols[k % 6], hair=(hairs[k % 6], (0.1 + 0.08 * (k % 3), 0.06, 0.03)))
                f.root.scale = (0.9, 0.9, 0.9)
                f.face(0, ['smile', 'happy', 'neutral'][k % 3])
                k += 1
        g = folk.guest('guest', (3.35, 3.9, 0), R(185))      # half behind the backdrop edge
        hz.light('AREA', 'key', (-1.5, -2.5, 3.0), 900, (1, 0.95, 0.9), 2.0, rot=(R(55), 0, R(-25)))
        hz.light('AREA', 'fill', (2.5, -2.0, 2.0), 300, (0.9, 0.95, 1.0), 2.0, rot=(R(60), 0, R(40)))
        shoot(key, (0.0, -4.2, 1.4), (0.2, 3, 1.25), 30)
    elif key == 'sleep':
        A.sky_world((0.02, 0.03, 0.08), (0.05, 0.06, 0.12), 0.4)
        with A.Set('bed'):
            b = A.bedroom('b')
        hz.key_energy(b['lamp'], 1, 0)
        hz._bsdf(b['shade']).inputs['Emission Strength'].default_value = 0.0
        kid = folk.Folk('kid', 'kid', (-0.15, 3.1, 0.74), 0)
        kid.root.rotation_euler = (R(-90), 0, R(90))   # lying on her back, head toward the headboard (x=-2)
        kid.face(0, 'neutral'); kid.face(0, 'blink')
        hz.ghost_mascot('boo', (-1.45, 2.8, 0.72), 0.26, rot_z=R(-60))
        hz.light('AREA', 'pflash', (1.75, 4.3, 2.3), 120, (1, 1, 1), 0.2, rot=(R(45), 0, R(135)))
        shoot(key, (1.8, 4.35, 2.45), (-1.0, 3.1, 0.6), 34, res=(900, 900))
    print('PHOTO', key, 'done')
