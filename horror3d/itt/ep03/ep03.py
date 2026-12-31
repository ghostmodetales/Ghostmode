"""EP03 "Next Door" (FAST PRODUCTION MODE, owner brief 2026-12-31): 18 lines, ~46 s, places ST / KT / BR only.
Reuses EP02's sets, SoftGB cast, helpers and camera code (copied from ep02.py). Built once per place by
itt/fast/bake_place.py (EP=ep03), then rendered by the three.js player."""
import sys, os, math, json, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'ep02'))   # town.py kit
_a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ARGS = dict(zip([x.lstrip('-') for x in _a[0::2]], _a[1::2]))
PLACE = ARGS.get('place', 'ST').upper()
_argv = sys.argv[:]
if PLACE == 'ST':
    os.environ['LOOK'] = 'D'; os.environ['LOOKDEV_ENV_ONLY'] = '1'
    sys.argv = [sys.argv[0]]
    try:
        runpy.run_path(os.path.join(HERE, '..', 'lookdev', 'scene.py'), run_name='__main__')
    except SystemExit:
        pass
    sys.argv = _argv
import bpy, hz, softgb as G, ashwood as A, town as TW
from mathutils import Vector, Quaternion
if PLACE != 'ST':
    hz.new_scene(spp=14, look='AgX - Punchy', exposure={'KT': 0.25, 'BR': 0.6}[PLACE])
    bpy.context.scene.cycles.adaptive_threshold = 0.03
    bpy.context.scene.render.use_motion_blur = True
    bpy.context.scene.render.motion_blur_shutter = 0.35; bpy.context.scene.render.motion_blur_position = 'START'
R = math.radians
D = bpy.data
o = hz.cli()
sc = bpy.context.scene
TEX = os.environ.get('SG_TEX', '/home/user/softgb_private/tex')
TM = {l['key']: l for l in json.load(open(os.path.join(HERE, 'vo', 'timing.json')))['lines']}
F = hz.T


def t_(k, frac=0.0):
    return TM[k]['start'] + frac * TM[k]['dur']


def S(k, frac=0.0):
    return F(t_(k, frac))


END = F(t_('L18', 1.0) + 0.6)


def rz_to(src, dst):
    """rig rotation that faces from src toward dst (rest pose faces +Y)"""
    return math.atan2(-(dst[0] - src[0]), dst[1] - src[1])


# ================================================================ shot list (key, frac, place, p0, t0, p1, t1, lens, roll, tag)
SH = []


def shot(key, frac, place, p0, t0, p1=None, t1=None, lens=32, roll=0.0, tag=''):
    SH.append(dict(key=key, frac=frac, place=place, p0=p0, t0=t0, p1=p1 or p0, t1=t1 or t0, lens=lens, roll=roll, tag=tag))


NP = (12.6, 6.3, 0.5)            # the porch next door (house 'n', set offset 12.5, 0.5)
OURP = (0.4, 5.55, 0.5)          # our porch
# ---- ST hook: a girl in a blue hoodie on the porch next door; her head snaps to us
shot('L01', 0.0, 'ST', (12.3, 2.1, 1.3), (12.6, 6.3, 1.12), (12.42, 3.0, 1.27), (12.6, 6.3, 1.12), 36, 1.5, 'hook')
shot('L02', 0.0, 'ST', (8.4, -3.4, 0.55), (12.5, 7.5, 3.6), (8.9, -2.4, 0.6), (12.5, 7.5, 3.9), 24, -2.0, 'looks_back')
shot('L03', 0.0, 'KT', (0.95, 2.25, 1.55), (-0.6, 3.95, 1.45), (0.8, 2.45, 1.52), (-0.6, 3.95, 1.45), 30, 2.0, 'tape')
shot('L04', 0.0, 'ST', (15.0, -3.4, 1.15), (13.2, -0.4, 0.95), (9.6, -3.4, 1.15), (8.2, -0.4, 0.95), 28, 0.0, 'pell')
shot('L05', 0.0, 'ST', (5.8, -7.8, 4.6), (8.5, 6.0, 1.8), (6.4, -7.2, 4.3), (8.7, 6.0, 1.8), 22, 0.0, 'nobody')
shot('L06', 0.0, 'BR', (0.35, 1.3, 1.45), (-0.45, 3.75, 1.2), (0.28, 1.5, 1.43), (-0.45, 3.75, 1.2), 30, -1.5, 'lily_window')
shot('L07', 0.0, 'KT', (-0.25, 1.0, 1.25), (0.3, 1.75, 0.85), (-0.2, 1.08, 1.24), (0.3, 1.75, 0.85), 30, 2.0, 'left_hand')
shot('L08', 0.0, 'BR', (-0.6, 3.25, 1.5), (-0.6, 4.6, 1.5), (-0.6, 3.55, 1.5), (-0.6, 4.6, 1.5), 36, 3.0, 'tap')
shot('L09', 0.0, 'BR', (1.65, 0.85, 1.35), (-0.45, 3.3, 0.85), (1.5, 1.0, 1.33), (-0.45, 3.3, 0.85), 24, 0.0, 'theo_goes')
shot('L10', 0.0, 'BR', (-0.25, 2.95, 1.0), (-0.3, 4.05, 0.85), (-0.25, 3.1, 0.98), (-0.3, 4.05, 0.85), 40, -2.0, 'whisper')
shot('L11', 0.0, 'KT', (-0.05, 2.3, 1.2), (0.45, 1.72, 0.88), (-0.02, 2.24, 1.19), (0.45, 1.72, 0.88), 32, 0.0, 'right_hand')
shot('L12', 0.0, 'KT', (-0.35, 1.3, 1.3), (-0.4, 2.55, 1.2), (-0.36, 1.42, 1.29), (-0.4, 2.55, 1.2), 44, 2.0, 'mom_name')
shot('L13', 0.0, 'ST', (3.6, 2.6, 1.65), (12.5, 7.3, 1.7), (6.2, 3.6, 1.6), (12.5, 7.3, 1.6), 28, 0.0, 'understand')
shot('L13', 0.62, 'ST', (12.5, 3.4, 0.6), (12.5, 7.5, 2.0), (12.5, 3.9, 0.62), (12.5, 7.5, 2.1), 26, -3.0, 'trades')
shot('L14', 0.0, 'BR', (-0.6, 4.35, 1.3), (-0.6, 3.4, 1.1), (-0.6, 4.3, 1.29), (-0.6, 3.4, 1.12), 30, 0.0, 'i_looked')
shot('L15', 0.0, 'ST', (12.6, 3.3, 1.25), (12.6, 6.3, 1.15), (12.6, 3.75, 1.22), (12.6, 6.3, 1.15), 40, 1.5, 'copy_smile')
shot('L16', 0.0, 'ST', (12.95, 3.4, 1.45), (12.92, 6.35, 1.1), (12.95, 3.65, 1.43), (12.92, 6.35, 1.1), 32, 0.0, 'hand')
shot('L16', 0.5, 'ST', (13.15, 5.0, 1.38), (13.22, 6.38, 1.22), (13.16, 5.15, 1.37), (13.22, 6.38, 1.22), 42, -2.0, 'real_theo')
shot('L17', 0.0, 'ST', (13.55, 6.75, 1.8), (0.9, 5.5, 1.0), (13.45, 6.7, 1.79), (0.9, 5.5, 1.0), 68, 0.0, 'now_me')
shot('L17', 0.55, 'BR', (0.75, 2.35, 1.15), (-1.15, 3.1, 0.95), (0.65, 2.45, 1.13), (-1.15, 3.1, 0.95), 34, 1.5, 'my_bed')
shot('L18', 0.0, 'ST', (12.3, 2.1, 1.3), (12.6, 6.3, 1.12), (12.42, 3.0, 1.27), (12.6, 6.3, 1.12), 36, 1.5, 'end_loop')

for i, s in enumerate(SH):
    s['f0'] = F(t_(s['key'], s['frac']) - (0.08 if s['frac'] == 0 else 0.0)) if i else 1
for i, s in enumerate(SH):
    s['f1'] = SH[i + 1]['f0'] - 1 if i + 1 < len(SH) else END
    s['i'] = i
MINE = [s for s in SH if s['place'] == PLACE]
BYTAG = {s['tag']: s for s in SH}


def fr(tag, frac=0.0):
    s = BYTAG[tag]
    return int(round(s['f0'] + frac * (s['f1'] - s['f0'])))


# ================================================================ helpers
CAST = {}
FACE = {}
WALKF = set()


def spawn(name, char, loc, rz):
    a = G.spawn(name, char, TEX, loc=loc, rot_z=rz)
    G.contact_shadow(a)
    CAST[name] = a; FACE[name] = []
    return a


def face(a, f, expr):
    FACE[a.name].append((f, expr))


BONES = ('Head', 'Uppertorso', 'Upperarm_L', 'Upperarm_R', 'Upperleg_L', 'Upperleg_R')


def pose(a, f, interp='BEZIER', **b):
    """full pose at f: unspecified bones go to rest (so nothing leaks across cuts)"""
    G.key(a, f, interp, **{k: b.get(k, (0, 0, 0)) for k in BONES})


def at(a, f, loc, rz):
    G.place(a, f, loc, rz)


def walk(a, f0, f1, p0, p1, run=False, rz=None):
    G.walk(a, f0, f1, p0, p1, step=5 if run else 9, swing=50 if run else 26, arm=46 if run else 22)
    if rz is not None:
        G.place(a, f0, None, rz); G.place(a, f1, None, rz)
    WALKF.add((a.name, f0))


def tremble(a, f0, f1, base, amp=1.2, every=3):
    for i, f in enumerate(range(f0, f1 + 1, every)):
        s = 1 if i % 2 else -1
        b = dict(base)
        h = b.get('Head', (0, 0, 0))
        b['Head'] = (h[0] + s * amp, h[1] + s * amp * 0.8, h[2])
        pose(a, f, 'LINEAR', **b)


def sit(a, f, seat_top, loc_xy, rz, **b):
    z = seat_top - 1.5 * a.stud
    at(a, f, (loc_xy[0], loc_xy[1], z), rz)
    b.setdefault('Upperleg_L', (90, 0, 0)); b.setdefault('Upperleg_R', (90, 0, 0))
    pose(a, f, **b)


def hide_char(a, spans_visible):
    """key the whole character (incl. its contact shadow) visible only inside the spans.
    The SoftGB rig DRIVES hide_render of its head variants and a driver beats keyframes (the 'floating head'
    bug of the first EP02 render): the head in use loses its driver, unused variants stay hidden."""
    objs = []
    for ob in set(a.coll.all_objects) | set(a.rig.children_recursive):
        if ob.type != 'MESH':
            continue
        ad = ob.animation_data
        if ad and any(d.data_path == 'hide_render' for d in ad.drivers):
            if ob.hide_render:
                continue
            ob.driver_remove('hide_render')
            try:
                ob.driver_remove('hide_viewport')
            except TypeError:
                pass
        if not ob.hide_render:
            objs.append(ob)
    TW.vis(objs, spans_visible)


def energy(light_name, keys):
    ld = D.objects[light_name].data
    for f, e in keys:
        ld.energy = e; ld.keyframe_insert('energy', frame=f)


def constant_all(idb):
    if idb.animation_data and idb.animation_data.action:
        for fc in hz._fcurves(idb.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'


def finish_cast():
    for n, a in CAST.items():
        if FACE[n]:
            G.faces(a, TEX, sorted(FACE[n]))
        ad = a.rig.animation_data
        if ad and ad.action:
            for fc in hz._fcurves(ad.action):
                if fc.data_path in ('location', 'rotation_euler'):
                    for kp in fc.keyframe_points:
                        f = int(round(kp.co[0]))
                        kp.interpolation = 'LINEAR' if (n, f) in WALKF else 'CONSTANT'


def all_walk_starts(a, starts):
    for f in starts:
        WALKF.add((a.name, f))


# ================================================================ places
def park_off(a, f):
    at(a, f, (40 + 2 * len(CAST), 60, -60), 0.0)


def build_ST():
    TW.street_extras(night=True)
    TW.car('car1', (1.8, -6.4, 0.0), (0.75, 0.1, 0.08))
    hz.light('POINT', 'nporchlamp', (13.35, 7.1, 2.5), 60, (1, 0.7, 0.35), 0.05)       # next door's lamp: ON by itself
    if 'npb' in D.materials:
        for n_ in D.materials['npb'].node_tree.nodes:
            if n_.type == 'EMISSION':
                n_.inputs['Strength'].default_value = 30
    lily2 = spawn('lily2', 'kid', NP, R(180))            # the copy
    lily2.rig.scale = lily2.rig.scale * 1.07             # slightly wrong: a little too tall
    lily = spawn('lily', 'kid', NP, R(180))              # the real Lily (ends up next door)
    theo2 = spawn('theo2', 'theo', (13.22, 6.38, 0.5), R(180))
    pell = spawn('pell', 'pell', (13.2, -0.4, 0.14), R(90))
    rwom = spawn('rwoman', 'rwoman', (2.0, -0.6, 0.14), R(-90))
    for a in (lily, theo2, pell, rwom):
        park_off(a, 1)
    # hook (L01-L02): the copy on the porch, side-on, then the head snaps to camera
    at(lily2, 1, NP, R(180)); face(lily2, 1, 'neutral')
    pose(lily2, 1, Head=(0, 70, 0)); pose(lily2, 16, Head=(0, 70, 0))
    pose(lily2, 19, 'LINEAR', Head=(-4, 0, 0)); face(lily2, 19, 'smile')
    pose(lily2, fr('looks_back'), Head=(-6, 0, 0))
    park_off(lily2, fr('looks_back', 1.0) + 1)
    # L04 Mr. Pell walks home staring at his shoes; a neighbour hurries the other way, eyes down too
    at(pell, fr('pell') - 6, (14.2, -0.4, 0.14), R(90)); face(pell, fr('pell'), 'uneasy')
    walk(pell, fr('pell') - 6, fr('pell', 1.0), (14.2, -0.4, 0.14), (8.6, -0.4, 0.14))
    G.key(pell, fr('pell'), Head=(34, 0, 0)); G.key(pell, fr('pell', 1.0), Head=(34, 0, 0))
    at(rwom, fr('pell') - 6, (6.5, -1.0, 0.14), R(-90)); face(rwom, fr('pell'), 'scared')
    walk(rwom, fr('pell') - 6, fr('pell', 1.0), (6.5, -1.0, 0.14), (12.5, -1.0, 0.14))
    G.key(rwom, fr('pell'), Head=(30, 0, 0)); G.key(rwom, fr('pell', 1.0), Head=(30, 0, 0))
    park_off(pell, fr('pell', 1.0) + 1); park_off(rwom, fr('pell', 1.0) + 1)
    # L05 / L13: the porch is empty. L15-L16: the copy smiles; the real Theo holds her hand, crying
    at(lily2, fr('copy_smile'), NP, R(180)); face(lily2, fr('copy_smile'), 'smile')
    pose(lily2, fr('copy_smile'), Head=(-4, 0, 0), Upperarm_L=(10, 0, 14))
    pose(lily2, fr('hand'), Head=(-2, -8, 0), Upperarm_L=(8, 0, 22))
    at(theo2, fr('hand'), (13.22, 6.38, 0.5), R(180)); face(theo2, fr('hand'), 'terrified')
    tremble(theo2, fr('hand'), fr('real_theo', 1.0), dict(Head=(-8, 0, 0), Upperarm_R=(32, 0, -16)), 1.6)
    park_off(lily2, fr('now_me')); park_off(theo2, fr('now_me'))
    # L17: the real Lily now on the porch next door, seen from behind, our house across the lawn;
    # on OUR porch the copy and the copy-Theo wave back
    at(lily, fr('now_me'), NP, rz_to(NP, OURP)); face(lily, fr('now_me'), 'terrified')
    pose(lily, fr('now_me'), Head=(0, 0, 0), Upperarm_R=(40, 0, 0))
    at(lily2, fr('now_me'), OURP, rz_to(OURP, NP)); face(lily2, fr('now_me'), 'smile')
    for k in range(5):
        pose(lily2, fr('now_me') + 5 * k, Upperarm_R=(160, 0, -20 if k % 2 else 10))
    park_off(lily2, fr('now_me', 1.0) + 1)
    # L18: back to frame 1, but it is the real Lily now, terrified, staring at us
    at(lily, fr('end_loop'), NP, R(180)); face(lily, fr('end_loop'), 'terrified')
    tremble(lily, fr('end_loop'), END, dict(Head=(-4, 0, 0), Upperarm_L=(14, 0, 2), Upperarm_R=(14, 0, -2)), 0.9)
    at(lily2, END - 34, (12.35, 7.15, 0.5), R(180)); face(lily2, END - 34, 'smile')          # last beat: the copy in the doorway behind her
    pose(lily2, END - 34, Head=(-6, 8, 0), Upperarm_R=(30, 0, -10))


def build_KT():
    A.kitchen('k')
    hz.cube('paper', (-0.6, 3.97, 1.55), (1.25, 0.012, 0.95), hz.mat('paperm', (0.86, 0.84, 0.78), 0.9))
    hz.cube('paperlines', (-0.6, 3.962, 1.62), (1.0, 0.004, 0.5), hz.mat('paperinkm', (0.55, 0.54, 0.52), 0.9))
    TW.vis([D.objects['paper'], D.objects['paperlines']], [(fr('tape', 0.45), END)])
    hz.cube('drawing', (0.12, 1.7, 0.776), (0.3, 0.22, 0.004), hz.mat('drawm', (0.96, 0.96, 0.94), 0.8))
    pend = hz.light('POINT', 'kpendant', (-0.4, 1.7, 2.1), 70, (1.0, 0.78, 0.5), size=0.25)
    hz.sphere('kshade', (-0.4, 1.7, 2.25), 0.22, hz.mat_emit('kshm', (1.0, 0.8, 0.55), 3.0), scale=(1, 1, 0.55))
    hz.light('AREA', 'kfront', (-0.4, -1.6, 1.8), 140, (1.0, 0.92, 0.85), size=3.0, rot=(R(80), 0, 0))
    lily = spawn('lily', 'kid', (-1.25, 1.7, 0.1), R(-90))
    theo = spawn('theo', 'theo', (0.45, 1.7, 0.1), R(90))
    mom = spawn('mom', 'mom', (-0.6, 3.45, 0.1), 0.0)
    SEAT = 0.475
    sit(lily, 1, SEAT, (-1.25, 1.7), R(-90)); sit(theo, 1, SEAT, (0.45, 1.7), R(90))
    face(lily, 1, 'uneasy'); face(theo, 1, 'smile')
    # L03 Mom presses newspaper over the window at sunset
    at(mom, 1, (-0.6, 3.45, 0.1), 0.0); face(mom, 1, 'uneasy')
    pose(mom, 1, Head=(-6, 0, 0), Upperarm_L=(120, 0, 10), Upperarm_R=(120, 0, -10))
    pose(mom, fr('tape', 0.45), Head=(-10, 0, 0), Upperarm_L=(150, 0, 18), Upperarm_R=(150, 0, -18))
    pose(mom, fr('tape', 0.8), Head=(-4, -20, 0), Upperarm_L=(140, 0, 30), Upperarm_R=(150, 0, -18))
    # L07 Theo draws with his LEFT hand
    for k in range(9):
        sit(theo, fr('left_hand') + 6 * k, SEAT, (0.45, 1.7), R(90), Head=(26, 0, 0), Upperarm_L=(52 + (6 if k % 2 else 0), 0, (8 if k % 2 else -4)))
    face(theo, fr('left_hand'), 'smile')
    # L11 morning: he eats with his RIGHT hand; L12 Mom hears her first name
    sit(mom, fr('right_hand'), SEAT, (-0.4, 2.55), R(180)); face(mom, fr('right_hand'), 'neutral')
    for k in range(8):
        sit(theo, fr('right_hand') + 6 * k, SEAT, (0.45, 1.7), R(90), Head=(14, 0, 0), Upperarm_R=(64 + (14 if k % 2 else 0), 0, 0))
    face(theo, fr('right_hand'), 'neutral')
    sit(mom, fr('mom_name'), SEAT, (-0.4, 2.55), R(180), Head=(6, 30, 0)); face(mom, fr('mom_name'), 'uneasy')
    face(mom, fr('mom_name', 0.5), 'scared'); sit(mom, fr('mom_name', 0.5), SEAT, (-0.4, 2.55), R(180), Head=(2, 40, 0), Uppertorso=(-6, 0, 0))
    sit(theo, fr('mom_name'), SEAT, (0.45, 1.7), R(90), Head=(0, 0, 0))
    sw = D.objects['ksunwin'].data
    for f, e, c in ((1, 120, (1.0, 0.6, 0.35)), (fr('right_hand'), 900, (1.0, 0.95, 0.88))):
        sw.energy = e; sw.color = c; sw.keyframe_insert('energy', frame=f); sw.keyframe_insert('color', frame=f)
    constant_all(sw)
    A.sky_world(top=(0.2, 0.3, 0.7), horizon=(1.0, 0.7, 0.5), strength=0.8)


def build_BR():
    A.bedroom('b', kid_posters=True)
    tape = hz.mat('tapem', (0.9, 0.85, 0.6), 0.8)
    for i, (x, y, r) in enumerate(((-0.9, 4.2, 20), (-0.35, 4.3, -35), (-0.6, 3.95, 70))):       # tape that fell off the glass
        hz.cube('tape%d' % i, (x, y, 0.004), (0.32, 0.05, 0.004), tape, rot=(0, 0, R(r)))
    hz.light('AREA', 'bhall', (2.3, 4.0, 1.6), 60, (1.0, 0.75, 0.45), size=0.8, rot=(R(90), 0, R(90)))
    hz.light('AREA', 'bmoonfill', (-0.6, 5.2, 1.8), 90, (0.55, 0.6, 1.0), size=1.2, rot=(R(-80), 0, 0))
    hz.light('AREA', 'bfront', (0.0, -1.5, 1.8), 40, (0.6, 0.65, 1.0), size=3.0, rot=(R(80), 0, 0))
    A.sky_world(top=(0.04, 0.05, 0.16), horizon=(0.15, 0.15, 0.3), strength=0.8)
    lily = spawn('lily', 'kid', (-0.45, 3.75, 0.0), R(180))
    theo = spawn('theo', 'theo', (0.8, 2.0, 0.0), R(0))
    lily2 = spawn('lily2', 'kid', (-1.15, 3.1, 0.0), R(-90))
    park_off(lily2, 1); park_off(theo, 1)
    # L06 Lily in front of her window (it can't be covered)
    at(lily, 1, (-0.45, 3.75, 0.0), R(180))                 # explicit frame-1 key (else her later bed key is held back to f1)
    face(lily, 1, 'uneasy'); pose(lily, 1, Head=(4, 10, 0), Upperarm_R=(24, 0, -8)); pose(lily, fr('tap') - 1, Head=(6, -12, 0), Upperarm_R=(24, 0, -8))
    # L08-L10: she sits on the bed with her back to the window; Theo goes to the glass, then whispers back
    sit(lily, fr('tap'), 0.55, (-0.7, 2.85), R(180)); face(lily, fr('tap'), 'scared')
    sit(lily, fr('theo_goes'), 0.55, (-0.7, 2.85), R(180), Head=(14, 0, 0)); face(lily, fr('theo_goes'), 'terrified')
    at(theo, fr('theo_goes') - 4, (0.8, 2.0, 0.0), R(0)); face(theo, fr('theo_goes'), 'neutral')
    walk(theo, fr('theo_goes') - 4, fr('theo_goes', 0.85), (0.8, 2.0, 0.0), (-0.3, 4.05, 0.0), rz=rz_to((0.8, 2.0), (-0.3, 4.05)))
    at(theo, fr('whisper'), (-0.3, 4.05, 0.0), R(180)); face(theo, fr('whisper'), 'uneasy')
    pose(theo, fr('whisper'), Head=(6, 0, 0), Upperarm_R=(70, 0, 60))
    pose(theo, fr('whisper', 0.5), Head=(8, 8, 0), Upperarm_R=(78, 0, 70))
    park_off(theo, fr('whisper', 1.0) + 1)
    # L14 "So tonight, I looked": back to the window, then she turns into the camera (the window's view)
    at(lily, fr('i_looked'), (-0.6, 3.4, 0.0), R(180)); face(lily, fr('i_looked'), 'scared')
    pose(lily, fr('i_looked'), Head=(0, 0, 0))
    at(lily, fr('i_looked', 0.45), (-0.6, 3.4, 0.0), R(180))
    at(lily, fr('i_looked', 0.62), (-0.6, 3.4, 0.0), R(0)); face(lily, fr('i_looked', 0.62), 'terrified')
    pose(lily, fr('i_looked', 0.62), Head=(-8, 0, 0), Upperarm_L=(30, 0, 10), Upperarm_R=(30, 0, -10))
    park_off(lily, fr('i_looked', 1.0) + 1)
    # L17b the copy in Lily's bed, smiling
    sit(lily2, fr('my_bed'), 0.58, (-1.15, 3.1), R(-90), Head=(-4, -6, 0)); face(lily2, fr('my_bed'), 'smile')


{'ST': build_ST, 'KT': build_KT, 'BR': build_BR}[PLACE]()
finish_cast()


def offstage_hide():
    """a character parked underground (z < -30) is not drawn at all: llvmpipe still rasterises and shadows it"""
    for a in CAST.values():
        if any(ob.animation_data and ob.animation_data.action and any(fc.data_path == 'hide_render'
               for fc in hz._fcurves(ob.animation_data.action)) for ob in a.coll.all_objects):
            continue                                   # already has explicit visibility keys
        fcz = None
        ad = a.rig.animation_data
        if ad and ad.action:
            fcz = next((fc for fc in hz._fcurves(ad.action) if fc.data_path == 'location' and fc.array_index == 2), None)
        zs = [fcz.evaluate(f) if fcz else a.rig.location.z for f in range(1, END + 2)]
        spans, f0 = [], None
        for i, z in enumerate(zs):
            f = i + 1
            if z > -30 and f0 is None:
                f0 = f
            if (z <= -30 or f == END + 1) and f0 is not None:
                spans.append((f0, f - 1)); f0 = None
        if spans != [(1, END)]:
            hide_char(a, spans)


ENGINE = ARGS.get('engine', 'cycles')
if ENGINE == 'eevee':
    offstage_hide()

# ================================================================ camera (quaternion keys, sign-matched; linear moves)
cam = D.objects.new('cam', D.cameras.new('cam')); hz.link(cam); sc.camera = cam
cam.data.dof.use_dof = False
cam.rotation_mode = 'QUATERNION'
cam.data.clip_start = 0.05
prev = None
for s in MINE:
    if False:                                               # (old) aim at the bell where it really is (evaluated pose)
        sc.frame_set(s['f0']); b = D.objects['bell'].matrix_world.translation.copy()
        s['p0'] = tuple(b + Vector((1.0, -1.5, -0.45))); s['t0'] = tuple(b)
        sc.frame_set(s['f1']); b = D.objects['bell'].matrix_world.translation.copy()
        s['p1'] = tuple(b + Vector((0.92, -1.4, -0.42))); s['t1'] = tuple(b)
    for f, p, t in ((s['f0'], s['p0'], s['t0']), (s['f1'], s['p1'], s['t1'])):
        cam.location = Vector(p)
        q = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), R(s['roll']))
        if prev is not None and prev.dot(q) < 0:
            q.negate()
        prev = q.copy(); cam.rotation_quaternion = q
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
        cam.data.lens = s['lens']; cam.data.keyframe_insert('lens', frame=f)
for ad in (cam.animation_data, cam.data.animation_data):
    for fc in hz._fcurves(ad.action):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
print('PLACE', PLACE, 'shots', len(MINE), 'frames', sum(s['f1'] - s['f0'] + 1 for s in MINE), 'END', END)

import builtins; builtins.EP02 = globals()          # for itt/fast/bake_place.py (build once, export)
if ARGS.get('list'):
    for s in SH:
        print('%2d %-4s %-5s %4d-%4d %s' % (s['i'], s['key'], s['place'], s['f0'], s['f1'], s['tag']))
    sys.exit(0)
if o.get('qc'):
    heads = [a for a in CAST.values()]
    for s in MINE:
        f = (s['f0'] + s['f1']) // 2
        sc.frame_set(f)
        from bpy_extras.object_utils import world_to_camera_view
        vis_ = []
        for a in heads:
            hp = a.head.matrix_world.translation
            v = world_to_camera_view(sc, cam, hp)
            if 0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0:
                vis_.append('%s(%.2f,%.2f)' % (a.name, v.x, v.y))
        print('QC %2d %-12s f%4d  %s' % (s['i'], s['tag'], f, ' '.join(vis_) or '-'))
    sys.exit(0)

sc.frame_start, sc.frame_end = 1, END
if o['spp']:
    sc.cycles.samples = o['spp']
sc.render.resolution_percentage = o['pct']
if ENGINE == 'eevee':
    import fastlook
    fastlook.lean_eevee(sc)
os.makedirs(o['out'], exist_ok=True)
if o.get('stills'):
    want = ARGS.get('only', '')
    for s in MINE:
        if want and s['tag'] not in want.split(','):
            continue
        f = int(s['f0'] + 0.55 * (s['f1'] - s['f0']))
        sc.frame_set(f)
        sc.render.filepath = os.path.join(o['out'], 's%02d_%s.png' % (s['i'], s['tag']))
        bpy.ops.render.render(write_still=True)
elif ENGINE == 'eevee':
    import fastlook
    print('FAST', fastlook.optimise(sc, skip_prefix=('d_',)), flush=True)
    fastlook.render_ranges([(max(s['f0'], o['start'] or 1), min(s['f1'], o['end'] or END)) for s in MINE
                            if min(s['f1'], o['end'] or END) >= max(s['f0'], o['start'] or 1)], o['out'])
else:
    for s in MINE:
        hz.render_range(max(s['f0'], o['start'] or 1), min(s['f1'], o['end'] or END), o['out'], 1)
