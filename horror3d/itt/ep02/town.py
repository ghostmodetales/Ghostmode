"""EP02 "The Count" set kit (v6, owner brief 2026-12-31). Imported by ep02.py after the lookdev environment is built.
Original props only (bmesh primitives from hz): street additions, cars, a bus, the 7-segment counters, shadow-only
figures, a ladder, a wrist bell, the cocoa mug, a grocery bag, the park with swings, stairs, peas.
"""
import math
import bpy, hz, ashwood as A
from mathutils import Vector, Matrix

R = math.radians
D = bpy.data


# ---------------------------------------------------------------- street additions (houses across the street, bushes, 3rd lamp)
def street_extras(night=True):
    for tag, x, wc, rc, dc in (('x1', -7.0, (0.98, 0.6, 0.5), (0.22, 0.2, 0.28), (0.15, 0.4, 0.22)),
                              ('x2', 6.5, (0.56, 0.88, 0.62), (0.34, 0.12, 0.1), (0.85, 0.72, 0.15))):
        with A.Set(tag, (x, -6.2, 0)) as s_:
            A.house(tag, wall_c=wc, roof_c=rc, door_c=dc, night=night, lit=('DL', 'R'), porch_lamp=night)
            A.house_details(tag)
            A.bush(tag + 'b', (-4.0, 5.9, 0), 0.6, flowers=(0.95, 0.8, 0.25), seed=3)
            A.hedge(tag + 'hg', (2.6, 5.6, 0.0), 4.0, col=(0.09, 0.34, 0.07))
        s_.root.rotation_euler = (0, 0, R(180))
    for tag, x, y, rz, wc in (('x3', 19.5, -6.2, 180, (0.82, 0.76, 0.98)), ('x4', -20.0, -6.2, 180, (0.98, 0.9, 0.62)),
                              ('n3', 25.0, 0.5, 0, (0.98, 0.68, 0.74)), ('n4', -13.0, 0.5, 0, (0.66, 0.8, 0.98))):
        with A.Set(tag, (x, y, 0)) as s_:
            A.house(tag, wall_c=wc, roof_c=(0.26, 0.24, 0.32), door_c=(0.7, 0.14, 0.1), night=night, lit=('L', 'DR'), porch_lamp=night)
            A.house_details(tag)
        s_.root.rotation_euler = (0, 0, R(rz))
    for i, x in enumerate((-17.0, -10.2, 15.6, 22.0)):
        A.bush('vb%d' % i, (x, 1.9, 0), 0.75, seed=11 + i)
        A.bush('fb%d' % i, (x + 3.0, -9.9, 0), 0.7, flowers=(0.95, 0.4, 0.55), seed=21 + i)
    for i, x in enumerate((-9.0, 4.0, 13.0)):                   # round game trees along the far verge
        tree('tr%d' % i, (x, -9.2, 0), seed=i)
    A.streetlight('sl3', x=22.0, y=-1.55, on=True, energy=520)
    with A.Set('x0', (0, 0, 0)):
        hz.cube('farlawn', (0, -11.6, 0.04), (70, 6.0, 0.08), D.materials['ylawn'])
    populate(night)


# ---------------------------------------------------------------- v8 street population (owner brief 2027-01-01: "populate streets")
def mailbox(tag, loc, col=(0.2, 0.3, 0.75), rz=0.0):
    x, y, z = loc
    hz.cube(tag + 'post', (x, y, z + 0.5), (0.08, 0.08, 1.0), hz.mat(tag + 'pm', (0.9, 0.9, 0.88), 0.6))
    hz.cube(tag + 'box', (x, y, z + 1.08), (0.24, 0.45, 0.22), hz.mat(tag + 'bm', col, 0.45), bevel=0.04)
    hz.cube(tag + 'flag', (x + 0.13, y - 0.05, z + 1.18), (0.02, 0.06, 0.2), hz.mat(tag + 'fm', (0.85, 0.1, 0.08), 0.5))


def trash_bin(tag, loc, col=(0.12, 0.42, 0.2)):
    x, y, z = loc
    m = hz.mat(tag + 'bm', col, 0.55)
    hz.cube(tag + 'body', (x, y, z + 0.45), (0.58, 0.62, 0.9), m, bevel=0.03)
    hz.cube(tag + 'lid', (x, y + 0.02, z + 0.93), (0.62, 0.68, 0.06), hz.mat(tag + 'lm', tuple(c * 0.8 for c in col), 0.5), bevel=0.02)


def bench(tag, loc, rz=0.0):
    with A.Set(tag, loc) as s_:
        wd = hz.mat(tag + 'porchwood', (0.55, 0.34, 0.18), 0.7); ir = hz.mat(tag + 'iron', (0.12, 0.12, 0.13), 0.5)
        for k in range(3):
            hz.cube(tag + 's%d' % k, (0, -0.12 + 0.13 * k, 0.45), (1.6, 0.11, 0.04), wd)
        for k in range(2):
            hz.cube(tag + 'b%d' % k, (0, 0.24, 0.62 + 0.14 * k), (1.6, 0.04, 0.1), wd)
        for sx in (-0.7, 0.7):
            hz.cube(tag + 'l%g' % sx, (sx, 0.06, 0.32), (0.06, 0.5, 0.64), ir)
    s_.root.rotation_euler = (0, 0, rz)


def sign(tag, loc, kind='stop'):
    x, y, z = loc
    hz.cyl(tag + 'pole', (x, y, z + 1.2), 0.04, 2.4, hz.mat(tag + 'pm', (0.6, 0.6, 0.62), 0.4, metal=0.6), 8)
    if kind == 'stop':
        hz.cyl(tag + 'plate', (x, y - 0.03, z + 2.3), 0.33, 0.03, hz.mat(tag + 'red', (0.8, 0.06, 0.05), 0.5), 8, rot=(R(90), 0, R(22.5)))
    else:
        hz.cube(tag + 'plate', (x, y - 0.03, z + 2.3), (0.9, 0.03, 0.22), hz.mat(tag + 'grn', (0.05, 0.4, 0.15), 0.5))


def populate(night=True):
    """dress the shared street (called by street_extras): parked cars both sides, mailboxes, bins, benches, signs,
    a second row of houses far down both ends and more trees, so wide shots never show an empty road."""
    cars = ((-14.5, -2.4, 0, (0.75, 0.1, 0.08)), (16.8, -2.4, 0, (0.15, 0.35, 0.7)), (-3.5, -6.6, R(180), (0.9, 0.9, 0.88)),
            (27.0, -6.6, R(180), (0.95, 0.7, 0.1)), (-24.0, -2.4, 0, (0.2, 0.55, 0.3)), (9.5, -6.6, R(180), (0.45, 0.2, 0.55)))
    for i, (x, y, rz, col) in enumerate(cars):
        car('pc%d' % i, (x, y, 0.0), col, rot_z=rz)
    cols = ((0.2, 0.3, 0.75), (0.15, 0.15, 0.16), (0.7, 0.15, 0.1), (0.2, 0.5, 0.25))
    for i, x in enumerate((-12.0, -6.0, 1.3, 11.2, 19.0, 25.0)):
        mailbox('mb%d' % i, (x, 0.55, 0.0), cols[i % 4])
        trash_bin('tb%d' % i, (x + 0.9, 0.5, 0.0), ((0.12, 0.42, 0.2), (0.15, 0.22, 0.55), (0.3, 0.3, 0.32))[i % 3])
    for i, x in enumerate((-20.0, -6.8, 6.5, 19.5)):
        mailbox('fmb%d' % i, (x + 2.0, -9.6, 0.0), cols[(i + 2) % 4])
    bench('bn0', (-9.0, -9.4, 0.0), R(180)); bench('bn1', (30.0, 0.7, 0.0))
    sign('sg0', (-28.0, -1.0, 0.0), 'stop'); sign('sg1', (33.0, -1.0, 0.0), 'street'); sign('sg2', (-28.0, -8.1, 0.0), 'street')
    for tag, x, y, rz, wc in (('x5', 33.0, -6.2, 180, (0.62, 0.85, 0.9)), ('x6', -31.0, -6.2, 180, (0.95, 0.78, 0.6)),
                              ('n5', 36.0, 0.5, 0, (0.85, 0.95, 0.7)), ('n6', -25.0, 0.5, 0, (0.98, 0.84, 0.9))):
        with A.Set(tag, (x, y, 0)) as s_:
            A.house(tag, wall_c=wc, roof_c=(0.3, 0.22, 0.2), door_c=(0.2, 0.35, 0.6), night=night, lit=('R',), porch_lamp=False)
        s_.root.rotation_euler = (0, 0, R(rz))
    for i, (x, y) in enumerate(((-17.5, 4.2), (20.5, 4.6), (-26.0, -11.0), (31.0, -11.5), (-1.0, -11.2), (7.8, 6.8))):
        tree('ptr%d' % i, (x, y, 0), h=3.8, seed=40 + i)


RESIDENT_SPOTS = (('rman', (6.5, -9.0, 0.14), R(0)), ('rwoman', (-6.8, -8.9, 0.14), R(0)), ('rgran', (12.9, 4.6, 0.5), R(180)),
                  ('rboy', (19.5, -8.9, 0.14), R(0)))


def residents(spawn, at, face, n=4, expr='neutral', spots=None):
    """background residents: they stand across the street / on porches and WATCH (the town has adapted). spawn/at/face are
    the episode's own helpers (cast bookkeeping, faces and frame-1 keys stay in one place). Returns the rigs."""
    out = []
    for i, (char, loc, rz) in enumerate((spots or RESIDENT_SPOTS)[:n]):
        a = spawn('bg%d' % i, char, loc, rz); at(a, 1, loc, rz); face(a, 1, expr); out.append(a)
    return out


def tree(tag, loc, h=3.4, seed=0):
    """v8: faceted game tree from the set kit (was 4 smooth balls on a stick)"""
    A.game_tree(tag, loc, h=h * 1.35, kind='pine' if seed % 3 == 2 else 'round', seed=seed, leaf=(0.2, 0.55, 0.12))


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
        for y in (-0.6, 0.6):
            hz.cube(tag + 'h%g' % y, (1.96, y, 0.72), (0.04, 0.3, 0.14), hz.mat_emit(tag + 'hl', (1, 0.95, 0.8), 0.0))
            hz.cube(tag + 't%g' % y, (-1.96, y, 0.72), (0.04, 0.3, 0.14), hz.mat_emit(tag + 'tl', (0.9, 0.05, 0.03), 2.0))
    s_.root.rotation_euler = (0, 0, rot_z)
    return s_


def bus(tag, loc):
    """a town bus parked along the curb (long axis X, door side facing +Y = the sidewalk). Returns the two door leaves."""
    with A.Set(tag, loc) as s_:
        paint = hz.mat(tag + 'paint', (0.98, 0.62, 0.08), 0.4, spec=0.5)
        stripe = hz.mat(tag + 'strm', (0.1, 0.3, 0.75), 0.4)
        gl = hz.mat(tag + 'glass', (0.12, 0.2, 0.26), 0.12, spec=0.8)
        hz.cube(tag + 'body', (0, 0, 1.75), (10.0, 2.5, 2.9), paint, bevel=0.18)
        hz.cube(tag + 'stripe', (0, 1.26, 1.05), (9.9, 0.02, 0.22), stripe)
        for i in range(6):
            hz.cube(tag + 'win%d' % i, (-3.6 + i * 1.35, 1.26, 2.25), (1.15, 0.03, 0.95), gl)
        hz.cube(tag + 'wind', (5.0, 0, 2.2), (0.04, 2.2, 1.3), gl)
        hz.cube(tag + 'sign', (5.02, 0, 3.0), (0.03, 1.6, 0.3), hz.mat_emit(tag + 'sgn', (1.0, 0.7, 0.2), 3.0))
        tyre = hz.mat(tag + 'tyre', (0.03, 0.03, 0.03), 0.8)
        for x in (-3.2, 3.4):
            for y in (-1.2, 1.2):
                hz.cyl(tag + 'w%g%g' % (x, y), (x, y, 0.5), 0.5, 0.32, tyre, 24, rot=(R(90), 0, 0))
        hz.cube(tag + 'dframe', (3.9, 1.255, 1.45), (1.3, 0.02, 2.3), hz.mat(tag + 'dfm', (0.15, 0.15, 0.17), 0.4))
        dL = hz.cube(tag + 'doorL', (3.6, 1.29, 1.45), (0.6, 0.05, 2.2), gl)
        dR = hz.cube(tag + 'doorR', (4.2, 1.29, 1.45), (0.6, 0.05, 2.2), gl)
        hz.light('AREA', tag + 'inner', (0, 0, 2.8), 120, (1.0, 0.9, 0.7), size=3.0, rot=(0, 0, 0))
    return s_, dL, dR


# ---------------------------------------------------------------- the counting display (7 segments, green)
SEG = {'a': (0, 1), 'b': (1, 0.5), 'c': (1, -0.5), 'd': (0, -1), 'e': (-1, -0.5), 'f': (-1, 0.5), 'g': (0, 0)}
DIG = {0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg', None: ''}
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
        loc = (x - sx * s * (0.95 if vert else 1.0), y + 0.158, z + sy * s * 1.9)     # face points +Y: mirror x
        segs[k] = (hz.cube(tag + 's' + k, loc, size, on), hz.cube(tag + 'o' + k, (loc[0], loc[1] - 0.003, loc[2]), (size[0], 0.004, size[2]), off))
    hz.light('POINT', tag + 'glow', (x, y + 0.45, z), 6.0, (0.3, 1.0, 0.45), size=0.15)
    DISPLAYS[tag] = segs
    return segs


def set_digit(tag, f, n):
    for k, (lit, _) in DISPLAYS[tag].items():
        lit.hide_render = k not in DIG[n]
        lit.keyframe_insert('hide_render', frame=f)


def digits(tag, keys):
    """keys = [(frame, n), ...]; n=None = all segments off"""
    for f, n in keys:
        set_digit(tag, f, n)


# ---------------------------------------------------------------- "them": casts a shadow, never seen
def unseen(tag, loc, h=1.9, rz=0.0):
    x, y, z = loc
    shm = hz.mat('unseen_m', (0.02, 0.02, 0.02), 1.0)
    k = h / 1.9
    parts = [hz.cube(tag + 'body', (x, y, z + 1.05 * k), (0.38 * k, 0.22 * k, 1.9 * k), shm),
             hz.sphere(tag + 'head', (x, y, z + 2.18 * k), 0.17 * k, shm, scale=(1, 1, 1.25)),
             hz.cube(tag + 'armL', (x - 0.24 * k, y, z + 1.05 * k), (0.09 * k, 0.09 * k, 1.35 * k), shm),
             hz.cube(tag + 'armR', (x + 0.24 * k, y, z + 1.05 * k), (0.09 * k, 0.09 * k, 1.35 * k), shm)]
    for u in parts:
        u.visible_camera = False; u.visible_diffuse = False; u.visible_glossy = False
        u.visible_transmission = False; u.visible_volume_scatter = False
        if rz:
            u.rotation_euler = (0, 0, rz)
    return parts


def vis(objs, spans, f_end=99999):
    """objs visible only inside [(f0, f1), ...] (CONSTANT keys)"""
    for ob in objs:
        ob.hide_render = True; ob.keyframe_insert('hide_render', frame=1)
        for f0, f1 in spans:
            ob.hide_render = False; ob.keyframe_insert('hide_render', frame=f0)
            ob.hide_render = True; ob.keyframe_insert('hide_render', frame=f1 + 1)


def show_from(objs, f0, f1=None):
    vis(objs, [(f0, f1 or 99999)])


# ---------------------------------------------------------------- props
def attach(obj, a, bone, world_loc):
    """Child-Of an object to a SoftGB bone, keeping it at world_loc in the CURRENT (rest) pose."""
    bpy.context.view_layer.update()
    obj.location = world_loc
    pb = a.rig.pose.bones[bone]
    con = obj.constraints.new('CHILD_OF'); con.target = a.rig; con.subtarget = bone
    con.inverse_matrix = (a.rig.matrix_world @ pb.matrix).inverted()
    return obj


def hand_world(a, side):
    """world position of the hand (bottom of the R6 arm block) in the current pose; side 'L' (-X) or 'R' (+X)"""
    bpy.context.view_layer.update()
    x = 1.5 if side == 'R' else -1.5
    return a.rig.matrix_world @ Vector((x, 0.0, 2.1))


def ladder(tag, loc, h=3.2, rz=0.0):
    with A.Set(tag, loc) as s_:
        m = hz.mat(tag + 'al', (0.75, 0.76, 0.8), 0.3, metal=0.9)
        for sx in (-0.24, 0.24):
            hz.cube(tag + 'rail%g' % sx, (sx, 0, h / 2), (0.05, 0.07, h), m)
        for i in range(9):
            hz.cube(tag + 'rung%d' % i, (0, 0, 0.3 + i * (h - 0.4) / 8), (0.5, 0.05, 0.04), m)
    s_.root.rotation_euler = (R(-12), 0, rz)
    return s_


def bell(tag):
    gold = hz.mat(tag + 'gold', (0.95, 0.72, 0.25), 0.22, metal=1.0)
    b = hz.sphere(tag, (0, 0, 0), 0.075, gold, scale=(1, 1, 1.1))
    hz.cyl(tag + 'band', (0, 0, 0.0), 0.09, 0.025, hz.mat(tag + 'bandm', (0.5, 0.1, 0.1), 0.6), 16)
    D.objects[tag + 'band'].parent = b
    return b


def mug(tag, loc):
    x, y, z = loc
    m = hz.mat(tag + 'cer', (0.92, 0.25, 0.22), 0.35, coat=0.4)
    cup = hz.cyl(tag, (x, y, z + 0.06), 0.055, 0.12, m, 24)
    handle = hz.cube(tag + 'h', (x + 0.07, y, z + 0.065), (0.03, 0.015, 0.07), m, bevel=0.01)
    cocoa = hz.cyl(tag + 'cocoa', (x, y, z + 0.112), 0.048, 0.008, hz.mat(tag + 'coc', (0.28, 0.14, 0.07), 0.25), 24)
    foam = hz.cyl(tag + 'foam', (x, y, z + 0.117), 0.03, 0.006, hz.mat(tag + 'fom', (0.95, 0.9, 0.82), 0.6), 16)
    steam = [hz.sphere(tag + 'st%d' % i, (x + 0.01 * i, y, z + 0.18 + 0.05 * i), 0.02 + 0.008 * i,
                       hz.mat(tag + 'stm', (1, 1, 1), 0.9)) for i in range(3)]
    return cup, [cocoa, foam], steam


def grocery_bag(tag, loc):
    x, y, z = loc
    paper = hz.mat(tag + 'pap', (0.72, 0.55, 0.34), 0.85)
    b = hz.cube(tag, (x, y, z), (0.26, 0.16, 0.32), paper, bevel=0.01)
    items = [hz.sphere(tag + 'ap%d' % i, (x - 0.06 + i * 0.06, y, z + 0.17), 0.045, hz.mat(tag + 'apm%d' % i, ((0.85, 0.1, 0.08), (0.9, 0.75, 0.1), (0.85, 0.1, 0.08))[i], 0.4)) for i in range(3)]
    hz.cyl(tag + 'bread', (x + 0.05, y + 0.03, z + 0.22), 0.04, 0.2, hz.mat(tag + 'brm', (0.82, 0.6, 0.32), 0.8), 12)
    for it in items + [D.objects[tag + 'bread']]:
        it.parent = b; it.location = it.location - Vector((x, y, z))
    return b, items


def stairs(tag, loc, n=6, rz=0.0):
    with A.Set(tag, loc) as s_:
        w = hz.mat_wood(tag + 'stw', (0.5, 0.32, 0.18), (0.3, 0.18, 0.08), plank=3.0)
        for i in range(n):
            hz.cube(tag + 'st%d' % i, (0, i * 0.26, 0.09 + i * 0.18), (0.9, 0.28, 0.18), w, bevel=0.01)
        hz.cube(tag + 'rail', (0.47, n * 0.13, 0.95 + n * 0.09), (0.04, n * 0.27, 0.05), w, rot=(R(35), 0, 0))
    s_.root.rotation_euler = (0, 0, rz)
    return s_


def peas_plate(tag, loc):
    x, y, z = loc
    hz.cyl(tag, (x, y, z), 0.13, 0.015, hz.mat(tag + 'pl', (0.95, 0.95, 0.93), 0.3), 32)
    pm = hz.mat(tag + 'pea', (0.28, 0.7, 0.12), 0.5)
    import random
    r = random.Random(3)
    for i in range(18):
        a, d = r.uniform(0, 6.28), r.uniform(0, 0.08)
        hz.sphere(tag + 'p%d' % i, (x + d * math.cos(a), y + d * math.sin(a), z + 0.02), 0.014, pm, seg=8)


# ---------------------------------------------------------------- the park (by the swings)
def park(tag='pk'):
    """local coords: lamp with its counter at (0, 0); swings behind it (+Y); bench left; far lamp across at (14, 9)"""
    grass = hz.mat_plaster(tag + 'grass', (0.12, 0.38, 0.07), 0.95, 0.3, 22)
    hz.plane(tag + 'lawn', (0, 0, 0), (140, 140), grass)
    path = hz.mat_plaster(tag + 'path', (0.62, 0.56, 0.48), 0.9, 0.2, 14)
    hz.cube(tag + 'path', (0, -1.6, 0.02), (40, 1.6, 0.04), path)
    hz.cube(tag + 'path2', (6, 4, 0.02), (1.4, 12, 0.04), path)
    sand = hz.mat_plaster(tag + 'sand', (0.86, 0.74, 0.5), 0.95, 0.3, 30)
    hz.cube(tag + 'sand', (0.0, 2.6, 0.02), (5.0, 2.6, 0.04), sand)
    frame = hz.mat(tag + 'frm', (0.85, 0.18, 0.15), 0.4, metal=0.4)
    for sx in (-2.2, 2.2):
        for dy in (-0.7, 0.7):
            hz.cyl(tag + 'leg%g%g' % (sx, dy), (sx, 2.6 + dy * 0.5, 1.2), 0.06, 2.6, frame, 12, rot=(R(-dy * 22), 0, 0))
    hz.cyl(tag + 'bar', (0, 2.6, 2.45), 0.07, 4.6, frame, 12, rot=(0, R(90), 0))
    seats = []
    chain = hz.mat(tag + 'chn', (0.6, 0.6, 0.62), 0.3, metal=1.0)
    seatm = hz.mat(tag + 'seat', (0.12, 0.35, 0.8), 0.5)
    for i, sx in enumerate((-1.0, 1.0)):
        with A.Set(tag + 'sw%d' % i, (sx, 2.6, 2.45)) as s_:
            for dx in (-0.22, 0.22):
                hz.cyl(tag + 'ch%d%g' % (i, dx), (dx, 0, -0.95), 0.012, 1.9, chain, 6)
            hz.cube(tag + 'seat%d' % i, (0, 0, -1.9), (0.5, 0.2, 0.05), seatm, bevel=0.01)
        seats.append(s_)
    wood = hz.mat_wood(tag + 'bw', (0.45, 0.28, 0.14), (0.25, 0.14, 0.06), plank=3.0)
    hz.cube(tag + 'bench', (-4.6, -0.4, 0.48), (1.8, 0.45, 0.06), wood)
    hz.cube(tag + 'benchb', (-4.6, -0.16, 0.8), (1.8, 0.05, 0.4), wood)
    for i, (x, y) in enumerate(((-7, 6), (6.5, 7.5), (-10, -4), (11, -3.5), (-3.5, 10), (14, 13), (0, 15))):
        tree(tag + 'tr%d' % i, (x, y, 0), h=3.8, seed=i)
    for i, x in enumerate((-12, -6, 9, 15)):
        A.bush(tag + 'bu%d' % i, (x, -4.2, 0), 0.7, flowers=(0.95, 0.5, 0.6) if i % 2 else None, seed=31 + i)
    fm = hz.mat(tag + 'fen', (0.2, 0.22, 0.2), 0.5, metal=0.6)
    for i in range(-20, 21):
        hz.cyl(tag + 'fp%d' % i, (i * 1.0, -5.4, 0.5), 0.025, 1.0, fm, 6)
    hz.cube(tag + 'frail', (0, -5.4, 0.95), (40, 0.04, 0.04), fm)
    A.streetlight(tag + 'L', x=-1.15, y=0.0, on=True, energy=900)          # bulb ends up right above (0, 0)
    A.streetlight(tag + 'F', x=12.85, y=9.0, on=True, energy=500)          # Mr. Pell's far lamp
    return seats
