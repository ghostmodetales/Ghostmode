"""EP05 "Ten Seconds" (FAST PRODUCTION MODE, owner brief 2026-12-31): 16 lines, ~46 s, places ST / KT only.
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
    hz.new_scene(spp=14, look='AgX - Punchy', exposure={'KT': 0.4, 'BR': 0.6}[PLACE])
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


END = F(t_('L16', 1.0) + 0.7)


def rz_to(src, dst):
    """rig rotation that faces from src toward dst (rest pose faces +Y)"""
    return math.atan2(-(dst[0] - src[0]), dst[1] - src[1])


# ================================================================ shot list (key, frac, place, p0, t0, p1, t1, lens, roll, tag)
SH = []


def shot(key, frac, place, p0, t0, p1=None, t1=None, lens=32, roll=0.0, tag=''):
    SH.append(dict(key=key, frac=frac, place=place, p0=p0, t0=t0, p1=p1 or p0, t1=t1 or t0, lens=lens, roll=roll, tag=tag))


SW = -0.4; Z0 = 0.14              # sidewalk line and height on the street
KH = Z0 + 1.17                    # kid head height on the sidewalk
LILY_RUN = ((9.0, SW, Z0), (3.6, SW, Z0))
HOOKCAM = ((6.4, -0.75, 1.42), (9.0, SW, KH + 0.45), (1.2, -0.75, 1.42), (3.6, SW, KH + 0.45), 38)
shot('L01', 0.0, 'ST', *HOOKCAM, roll=-2.0, tag='hook')
shot('L02', 0.0, 'ST', (-3.0, -2.6, 1.7), (16.0, -0.8, 1.6), (-2.2, -2.5, 1.68), (16.0, -0.8, 1.6), 30, 1.0, 'street')
shot('L03', 0.0, 'KT', (-0.18, 4.75, 1.62), (-0.6, 3.3, 1.5), (-0.22, 4.62, 1.61), (-0.6, 3.3, 1.5), 40, 1.5, 'counts')
shot('L04', 0.0, 'ST', (12.2, -0.75, 1.38), (15.2, SW, KH), (10.4, -0.75, 1.38), (13.2, SW, KH), 40, 0.0, 'walk')
shot('L05', 0.0, 'ST', (11.7, 0.1, 1.5), (24.3, -1.55, 4.4), (11.75, 0.1, 1.5), (24.3, -1.55, 4.6), 30, 2.0, 'first')
shot('L06', 0.0, 'ST', (12.3, -0.9, 0.95), (12.9, SW, KH + 0.1), (12.25, -0.95, 0.92), (12.9, SW, KH + 0.12), 30, -3.0, 'next')
shot('L07', 0.0, 'ST', (7.0, -4.2, 1.2), (8.5, SW, 1.0), (2.6, -4.2, 1.2), (3.6, SW, 1.0), 28, 0.0, 'run')
shot('L08', 0.0, 'ST', (0.95, 2.2, 1.0), (0.35, 5.95, 1.9), (0.95, 2.4, 1.0), (0.35, 5.95, 1.9), 38, 2.0, 'door')
shot('L09', 0.0, 'ST', (0.8, 6.65, 1.95), (0.2, 3.6, 1.05), (0.8, 6.6, 1.95), (0.25, 4.6, 1.15), 26, 2.0, 'onetwo')
shot('L10', 0.0, 'KT', (2.45, 1.95, 1.78), (0.6, 1.93, 1.3), (2.38, 1.95, 1.76), (0.6, 1.93, 1.3), 40, -1.5, 'hug')
shot('L11', 0.0, 'KT', (0.85, 0.85, 1.4), (0.6, 2.35, 1.55), (0.83, 0.95, 1.4), (0.6, 2.35, 1.55), 40, 1.5, 'count_me')
shot('L11', 0.55, 'KT', (0.05, 2.3, 1.58), (0.6, 1.45, 1.25), (0.08, 2.25, 1.57), (0.6, 1.45, 1.25), 40, -1.5, 'lily_counted')
shot('L12', 0.0, 'KT', (0.62, 1.35, 1.55), (0.6, 2.4, 1.6), (0.62, 1.5, 1.56), (0.6, 2.4, 1.6), 45, 2.5, 'allhere')
shot('L13', 0.0, 'KT', (-0.25, 1.95, 1.6), (0.6, 1.45, 1.27), (-0.22, 1.92, 1.59), (0.6, 1.45, 1.27), 40, -2.0, 'knock')
shot('L14', 0.0, 'KT', (1.6, 1.15, 1.5), (-0.6, 4.4, 1.5), (1.5, 1.35, 1.5), (-0.6, 4.4, 1.5), 48, 1.0, 'window')
shot('L15', 0.0, 'KT', (0.6, 0.9, 1.56), (0.6, 2.15, 1.62), (0.6, 0.97, 1.56), (0.6, 2.15, 1.62), 32, -3.0, 'never')
shot('L16', 0.0, 'ST', *HOOKCAM, roll=-2.0, tag='end_loop')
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


def long_arms(a, f, k=1.6):
    """the reveal: arms slowly too long (pose-bone scale along the arm), CONSTANT keys"""
    for b in ('Upperarm_L', 'Upperarm_R'):
        pb = a.rig.pose.bones.get(b.replace('_', '.'))
        if not pb:
            continue
        pb.scale = (1, 1, 1); pb.keyframe_insert('scale', frame=1)
        pb.scale = (1, k, 1); pb.keyframe_insert('scale', frame=f)
    for fc in hz._fcurves(a.rig.animation_data.action):
        if fc.data_path.endswith('.scale'):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'


def lamp(tag, f, on, flicker=False):
    """street lamp on/off (light + bulb emission); flicker = 3 quick blinks before going out"""
    L = D.objects[tag + 'sl']; m = D.materials[tag + 'slb']
    seq = [(f - 7, 0), (f - 5, 1), (f - 3, 0), (f - 2, 1), (f, 0)] if flicker else [(f, 1 if on else 0)]
    for ff, v in seq:
        hz.key_energy(L, max(1, ff), L['e0'] * v); hz.key_emit(m, max(1, ff), 40 * v)


def build_ST():
    TW.street_extras(night=True)
    hz.light('POINT', 'ourporchlamp', (0.4, 6.5, 2.6), 70, (1, 0.72, 0.4), 0.05)
    for t in ('sl', 'sl2', 'sl3'):
        D.objects[t + 'sl']['e0'] = D.objects[t + 'sl'].data.energy
        lamp(t, 1, True)
        D.objects[t + 'slbulb'].scale = (3.0, 2.2, 1.4)              # lamp heads readable at phone size
    for nd in sc.world.node_tree.nodes:                     # night sky, so the lamps read (EP04 was dusk); recolour the existing ramp
        if nd.type == 'VALTORGB':
            nd.color_ramp.elements[0].color = (0.2, 0.24, 0.5, 1); nd.color_ramp.elements[1].color = (0.03, 0.05, 0.2, 1)
    lily = spawn('lily', 'kid', LILY_RUN[0], R(90))
    mom = spawn('mom', 'mom', (0.35, 5.95, 0.5), R(180))          # the thing at the door
    mom.rig.scale = mom.rig.scale * 1.07
    mom2 = spawn('mom2', 'mom', (9.0, SW, Z0), R(90))             # the real Mom (ending)
    park_off(mom, 1); park_off(mom2, 1)
    # hook: running for her life, terrified, the lamp behind her goes out
    walk(lily, 1, fr('hook', 1.0), LILY_RUN[0], LILY_RUN[1], run=True); face(lily, 1, 'terrified')
    lamp('sl3', 1, False); lamp('sl2', 34, False, flicker=True)
    # L02 normal night: every lamp on, empty street
    for t in ('sl2', 'sl3'):
        lamp(t, fr('street'), True)
    park_off(lily, fr('street'))
    # L04 walking home under the lamp, hands in pocket; L05 looks back: the far lamp dies; L06 the one above her
    walk(lily, fr('walk'), fr('walk', 1.0), (15.6, SW, Z0), (13.2, SW, Z0)); face(lily, fr('walk'), 'neutral')
    face(lily, fr('walk', 0.6), 'uneasy')
    at(lily, fr('first'), (12.9, SW, Z0), R(-90)); pose(lily, fr('first'), Head=(-4, 0, 0)); face(lily, fr('first'), 'uneasy')
    lamp('sl3', fr('first', 0.45), False, flicker=True)
    pose(lily, fr('first', 0.5), Head=(-2, -8, 0))
    at(lily, fr('next'), (12.9, SW, Z0), R(90)); face(lily, fr('next'), 'scared')
    pose(lily, fr('next'), Head=(-18, 0, 0), Upperarm_L=(20, 0, 10), Upperarm_R=(20, 0, -10))
    lamp('sl2', fr('next', 0.3), False, flicker=True)
    face(lily, fr('next', 0.5), 'terrified')
    # L07 run; L08 the thing holds the door open, smiling while it screams her name (the clue); L09 3-2-1
    walk(lily, fr('run'), fr('run', 1.0), (8.5, SW, Z0), (3.6, SW, Z0), run=True); face(lily, fr('run'), 'terrified')
    at(mom, fr('door'), (0.35, 5.95, 0.5), R(180)); face(mom, fr('door'), 'smile')
    pose(mom, fr('door'), Head=(-6, 0, 6), Upperarm_R=(95, 0, 4), Upperarm_L=(30, 0, -6))
    pose(mom, fr('door', 0.5), Head=(-8, 0, -6), Upperarm_R=(110, 0, 4), Upperarm_L=(30, 0, -6))
    walk(lily, fr('door'), fr('door', 1.0), (-0.35, 0.4, Z0), (0.05, 3.0, 0.3), run=True)
    walk(lily, fr('onetwo'), fr('onetwo', 1.0), (0.05, 3.0, 0.3), (0.3, 5.2, 0.5), run=True)
    pose(mom, fr('onetwo'), Head=(-6, 0, 0), Upperarm_R=(80, 0, 20), Upperarm_L=(80, 0, -20))
    lamp('sl', fr('onetwo', 0.85), False)
    park_off(lily, fr('onetwo', 1.0) + 1); park_off(mom, fr('onetwo', 1.0) + 1)
    # L16 = frame 1 again, with the new meaning: the REAL Mom is the one running in the dark; last beat: our porch lamp clicks off
    walk(mom2, fr('end_loop'), END, (9.0, SW, Z0), (3.4, SW, Z0), run=True); face(mom2, fr('end_loop'), 'terrified')
    face(mom2, END - 14, 'scared')
    energy('ourporchlamp', [(1, 70), (END - 12, 70), (END - 11, 0)])
    for t in ('sl', 'sl2', 'sl3'):
        lamp(t, fr('end_loop'), False)


def build_KT():
    A.kitchen('k')
    hz.light('POINT', 'kpendant', (-0.4, 1.7, 2.1), 90, (1.0, 0.8, 0.55), size=0.25)
    hz.sphere('kshade', (-0.4, 1.7, 2.25), 0.22, hz.mat_emit('kshm', (1.0, 0.8, 0.55), 3.0), scale=(1, 1, 0.55))
    hz.light('AREA', 'kfront', (-0.4, -1.6, 1.8), 220, (1.0, 0.93, 0.86), size=3.0, rot=(R(80), 0, 0))
    mom = spawn('mom', 'mom', (-0.6, 3.3, 0.1), 0.0)
    lily = spawn('lily', 'kid', (0.6, 1.6, 0.1), 0.0)
    mom2 = spawn('mom2', 'mom', (-0.6, 4.55, 0.1), R(180))      # the real Mom, outside the window
    # L03 Mom (the real one) at the window, counting the lamps with her finger
    at(mom, 1, (-0.6, 3.3, 0.1), 0.0); face(mom, 1, 'uneasy')
    pose(mom, 1, Head=(-6, 0, 0), Upperarm_R=(95, 0, -16), Upperarm_L=(10, 0, 4))
    pose(mom, fr('counts', 0.35), Head=(-6, -10, 0), Upperarm_R=(97, 0, -6), Upperarm_L=(10, 0, 4))
    pose(mom, fr('counts', 0.7), Head=(-6, 12, 0), Upperarm_R=(97, 0, -26), Upperarm_L=(10, 0, 4))
    park_off(lily, 1); park_off(mom2, 1)
    # L10 the hug (it is the thing now: slightly too tall)
    at(mom, fr('hug'), (0.6, 2.15, 0.1), R(180)); face(mom, fr('hug'), 'smile')
    mom.rig.scale = mom.rig.scale * 1.07
    pose(mom, fr('hug'), Head=(14, 0, 8), Upperarm_L=(45, 0, 30), Upperarm_R=(45, 0, -30))
    at(lily, fr('hug'), (0.6, 1.72, 0.1), 0.0); face(lily, fr('hug'), 'scared')
    pose(lily, fr('hug'), Head=(-14, -35, 0), Upperarm_L=(60, 0, 20), Upperarm_R=(60, 0, -20))
    face(lily, fr('hug', 0.6), 'uneasy')
    # L11 arm's length, counting: head, hands, feet (Mom's head follows); Lily's face as she is counted
    at(lily, fr('count_me'), (0.6, 1.45, 0.1), 0.0)
    pose(lily, fr('count_me'), Head=(-10, 0, 0), Upperarm_L=(8, 0, 6), Upperarm_R=(8, 0, -6))
    pose(mom, fr('count_me'), Head=(10, 0, 0), Upperarm_L=(92, 0, 2), Upperarm_R=(92, 0, -2))
    pose(mom, fr('count_me', 0.3), Head=(22, 0, 0), Upperarm_L=(92, 0, 2), Upperarm_R=(92, 0, -2))
    pose(mom, fr('lily_counted'), Head=(32, 0, 0), Upperarm_L=(92, 0, 2), Upperarm_R=(92, 0, -2))
    face(lily, fr('lily_counted'), 'scared')
    pose(lily, fr('lily_counted', 0.5), Head=(-12, 0, 0), Upperarm_L=(30, 0, 30), Upperarm_R=(8, 0, -6))
    # L12 the smile that never moves
    pose(mom, fr('allhere'), Head=(-2, 0, 11), Upperarm_L=(92, 0, 2), Upperarm_R=(92, 0, -2))
    # L13 knock knock on the window: Lily's head snaps toward it; L14 the real Mom outside, pleading; the thing turns
    face(lily, fr('knock'), 'uneasy'); pose(lily, fr('knock'), Head=(-6, 0, 0))
    pose(lily, fr('knock', 0.35), 'LINEAR', Head=(-8, 40, 0)); face(lily, fr('knock', 0.4), 'scared')
    at(mom2, fr('window'), (-0.6, 4.5, 0.1), R(180)); face(mom2, fr('window'), 'terrified')
    for k in range(5):
        pose(mom2, fr('window') + 7 * k, 'LINEAR', Head=(4, 0, 0), Upperarm_R=(150 if k % 2 else 132, 0, 8), Upperarm_L=(140, 0, -8))
    pose(mom, fr('window'), Head=(-2, 0, 10), Upperarm_L=(92, 0, 2), Upperarm_R=(92, 0, -2))
    pose(mom, fr('window', 0.55), Head=(-2, 0, 10), Upperarm_L=(92, 0, 2), Upperarm_R=(92, 0, -2))
    pose(mom, fr('window', 0.55) + 3, 'LINEAR', Head=(-2, 150, 6), Upperarm_L=(92, 0, 2), Upperarm_R=(92, 0, -2))
    # L15 low angle on the thing: head snapped round, arms grown long on Lily's shoulders
    pose(mom, fr('never'), Head=(-6, 0, 12), Upperarm_L=(96, 0, 2), Upperarm_R=(96, 0, -2))
    long_arms(mom, fr('never'), 1.3)
    tremble(mom, fr('never', 0.6), fr('never', 1.0), dict(Head=(-12, 0, 12), Upperarm_L=(96, 0, 2), Upperarm_R=(96, 0, -2)), 1.6, every=2)
    park_off(mom2, fr('never'))
    sw = D.objects['ksunwin'].data
    sw.energy = 40; sw.color = (0.5, 0.6, 1.0); sw.keyframe_insert('energy', frame=1); sw.keyframe_insert('color', frame=1)
    A.sky_world(top=(0.04, 0.05, 0.16), horizon=(0.15, 0.15, 0.3), strength=0.8)


{'ST': build_ST, 'KT': build_KT}[PLACE]()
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
