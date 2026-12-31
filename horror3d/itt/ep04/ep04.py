"""EP04 "After Midnight" (FAST PRODUCTION MODE, owner brief 2026-12-31): 16 lines, ~46 s, places ST / KT only.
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


END = F(t_('L16', 1.0) + 0.6)


def rz_to(src, dst):
    """rig rotation that faces from src toward dst (rest pose faces +Y)"""
    return math.atan2(-(dst[0] - src[0]), dst[1] - src[1])


# ================================================================ shot list (key, frac, place, p0, t0, p1, t1, lens, roll, tag)
SH = []


def shot(key, frac, place, p0, t0, p1=None, t1=None, lens=32, roll=0.0, tag=''):
    SH.append(dict(key=key, frac=frac, place=place, p0=p0, t0=t0, p1=p1 or p0, t1=t1 or t0, lens=lens, roll=roll, tag=tag))


DAD = (0.35, 5.6, 0.5)            # Dad on our porch, facing the door (+Y)
HOOKCAM = ((0.25, 6.75, 2.0), (0.35, 5.6, 1.98), (0.25, 6.62, 2.0), (0.35, 5.6, 1.98), 30)
shot('L01', 0.0, 'ST', *HOOKCAM, roll=2.0, tag='hook')
shot('L02', 0.0, 'ST', (-1.6, 0.2, 2.0), (0.35, 5.6, 1.9), (-1.4, 0.6, 2.0), (0.35, 5.6, 1.9), 34, -1.5, 'street')
shot('L03', 0.0, 'KT', (0.95, 2.25, 1.55), (-0.6, 3.6, 1.4), (0.8, 2.45, 1.52), (-0.6, 3.6, 1.4), 30, 2.0, 'locks')
shot('L04', 0.0, 'KT', (-0.3, 1.75, 1.15), (-1.25, 1.7, 1.0), (-0.38, 1.75, 1.14), (-1.25, 1.7, 1.0), 40, -1.5, 'lily')
shot('L05', 0.0, 'ST', (3.5, -2.5, 0.6), (1.2, 3.0, 0.9), (3.2, -2.2, 0.62), (1.2, 3.0, 0.9), 22, 0.0, 'driveway')
shot('L06', 0.0, 'ST', (2.3, 5.2, 1.9), (0.4, 6.1, 1.75), (2.15, 5.28, 1.89), (0.4, 6.1, 1.75), 28, 1.5, 'knock')
shot('L07', 0.0, 'ST', (-0.9, 6.6, 1.95), (0.35, 5.6, 1.95), (-0.82, 6.55, 1.95), (0.35, 5.6, 1.95), 40, 0.0, 'plead')
shot('L08', 0.0, 'KT', (0.3, 0.9, 1.4), (-1.25, 2.0, 1.1), (0.2, 1.0, 1.39), (-1.25, 2.0, 1.1), 30, -2.0, 'pull')
shot('L09', 0.0, 'ST', (0.5, 6.5, 2.05), (0.35, 5.6, 2.0), (0.48, 6.42, 2.05), (0.35, 5.6, 2.0), 50, 1.0, 'crying')
shot('L10', 0.0, 'ST', (-0.45, 6.68, 1.98), (0.33, 5.68, 1.98), (-0.4, 6.62, 1.98), (0.33, 5.68, 1.98), 50, -2.0, 'whisper')
shot('L11', 0.0, 'KT', (-1.0, 0.45, 2.0), (-1.3, 2.3, 1.05), (-1.02, 0.6, 1.98), (-1.3, 2.3, 1.05), 22, 3.0, 'arms')
shot('L11', 0.55, 'KT', (-0.62, 2.15, 1.15), (-1.25, 1.72, 1.05), (-0.65, 2.1, 1.15), (-1.25, 1.72, 1.05), 36, -2.0, 'lily_sees')
shot('L12', 0.0, 'ST', (0.4, 2.4, 1.5), (0.35, 6.0, 1.6), (0.4, 2.9, 1.5), (0.35, 6.0, 1.6), 35, 0.0, 'past')
shot('L13', 0.0, 'KT', (-1.2, 1.4, 1.75), (-1.3, 2.45, 1.72), (-1.21, 1.5, 1.75), (-1.3, 2.45, 1.72), 45, 2.5, 'smile')
shot('L14', 0.0, 'ST', (-0.25, 6.7, 1.75), (0.35, 5.6, 2.0), (-0.22, 6.64, 1.76), (0.35, 5.6, 2.0), 32, 0.0, 'unlock')
shot('L15', 0.0, 'KT', (0.2, 1.3, 1.4), (-1.3, 2.45, 1.6), (0.1, 1.4, 1.42), (-1.3, 2.45, 1.6), 30, -3.0, 'laugh')
shot('L16', 0.0, 'ST', *HOOKCAM, roll=2.0, tag='end_loop')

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


def build_ST():
    TW.street_extras(night=True)
    hz.light('POINT', 'ourporchlamp', (0.4, 6.5, 2.6), 70, (1, 0.72, 0.4), 0.05)
    hz.light('AREA', 'dadkey', (0.3, 6.6, 1.9), 30, (1.0, 0.85, 0.7), size=0.8, rot=(R(-90), 0, 0))   # soft face fill from the door glass
    dad = spawn('dad', 'dad', DAD, R(0))
    mom = spawn('mom', 'mom', (0.35, 5.6, 0.5), R(0))
    mom.rig.scale = mom.rig.scale * 1.07
    at(dad, 1, DAD, R(0)); park_off(mom, 1)
    # hook: knocking, scared; his head snaps up to the peephole on "never open the door"
    face(dad, 1, 'scared')
    for k in range(4):
        pose(dad, 1 + 5 * k, 'LINEAR', Head=(14, 0, 0), Upperarm_R=(120 if k % 2 else 95, 0, -6))
    pose(dad, 22, Head=(14, 0, 0), Upperarm_R=(95, 0, -6)); pose(dad, 25, 'LINEAR', Head=(-8, 0, 3), Upperarm_R=(120, 0, -6))
    face(dad, 25, 'terrified')
    park_off(dad, fr('street', 0.6))                     # the porch empties: he is not home yet (L02-L05)
    # L06 knocks, L07 pleads, L09 crying with both hands on the door, L10 whispers
    at(dad, fr('knock'), DAD, R(0)); face(dad, fr('knock'), 'uneasy')
    for k in range(3):
        pose(dad, fr('knock') + 9 * k, Head=(6, 0, 0), Upperarm_R=(100, 0, -4)); pose(dad, fr('knock') + 9 * k + 4, 'LINEAR', Head=(6, 0, 0), Upperarm_R=(122, 0, -4))
    pose(dad, fr('plead'), Head=(-4, -6, 3), Upperarm_L=(60, 0, 14), Upperarm_R=(60, 0, -14)); face(dad, fr('plead'), 'scared')
    pose(dad, fr('plead', 0.6), Head=(-6, 4, -3), Upperarm_L=(70, 0, 18), Upperarm_R=(66, 0, -14))
    face(dad, fr('crying'), 'terrified')
    tremble(dad, fr('crying'), fr('crying', 1.0), dict(Head=(4, 0, 0), Upperarm_L=(150, 0, 8), Upperarm_R=(150, 0, -8)), 1.4)
    pose(dad, fr('whisper'), Head=(4, 0, 4), Upperarm_L=(140, 0, 10)); face(dad, fr('whisper'), 'uneasy')
    pose(dad, fr('whisper', 0.7), Head=(6, 0, 6), Upperarm_L=(145, 0, 10))
    park_off(dad, fr('past'))
    # L12 ten years ago: Mom came home after midnight; she stands at the door, too still, smiling
    at(mom, fr('past'), (0.35, 5.6, 0.5), R(180)); face(mom, fr('past'), 'smile')
    pose(mom, fr('past'), Head=(-4, 0, 8))
    park_off(mom, fr('past', 1.0) + 1)
    # L14 the locks: Dad hears them, hope
    at(dad, fr('unlock'), DAD, R(0)); face(dad, fr('unlock'), 'uneasy')
    pose(dad, fr('unlock'), Head=(-6, 0, 0), Upperarm_L=(40, 0, 10), Upperarm_R=(40, 0, -10))
    face(dad, fr('unlock', 0.5), 'smile')
    # L16 = frame 1 again; last beat: Mom's too-long arm reaches past us from INSIDE the house, Dad sees it
    at(dad, fr('end_loop'), DAD, R(0)); face(dad, fr('end_loop'), 'scared')
    for k in range(6):
        pose(dad, fr('end_loop') + 5 * k, 'LINEAR', Head=(10, 0, 0), Upperarm_R=(120 if k % 2 else 95, 0, -6))
    pose(dad, END - 30, Head=(-8, 0, 0), Upperarm_L=(30, 0, 10), Upperarm_R=(30, 0, -10)); face(dad, END - 30, 'terrified')
    at(mom, END - 40, (0.15, 7.0, 0.5), R(180)); face(mom, END - 40, 'smile')
    pose(mom, END - 40, Upperarm_R=(40, 0, 6)); pose(mom, END - 26, Upperarm_R=(92, 0, 6))
    long_arms(mom, END - 40, 1.75)


def build_KT():
    A.kitchen('k')
    pend = hz.light('POINT', 'kpendant', (-0.4, 1.7, 2.1), 90, (1.0, 0.8, 0.55), size=0.25)
    hz.sphere('kshade', (-0.4, 1.7, 2.25), 0.22, hz.mat_emit('kshm', (1.0, 0.8, 0.55), 3.0), scale=(1, 1, 0.55))
    hz.light('AREA', 'kfront', (-0.4, -1.6, 1.8), 220, (1.0, 0.93, 0.86), size=3.0, rot=(R(80), 0, 0))
    lily = spawn('lily', 'kid', (-1.25, 1.7, 0.1), R(-90))
    mom = spawn('mom', 'mom', (-0.6, 3.45, 0.1), 0.0)
    SEAT = 0.475
    sit(lily, 1, SEAT, (-1.25, 1.7), R(-90)); face(lily, 1, 'uneasy')
    # L03 Mom checks the locks/window
    at(mom, 1, (-0.6, 3.45, 0.1), 0.0); face(mom, 1, 'uneasy')
    pose(mom, 1, Head=(-6, 0, 0), Upperarm_L=(110, 0, 10), Upperarm_R=(95, 0, -10))
    pose(mom, fr('locks', 0.5), Head=(-4, -25, 0), Upperarm_L=(115, 0, 14), Upperarm_R=(100, 0, -10))
    # L04 Lily: proud, then the clock
    sit(lily, fr('lily'), SEAT, (-1.25, 1.7), R(-90), Head=(-6, 0, 4), Upperarm_R=(40, 0, 0)); face(lily, fr('lily'), 'smile')
    sit(lily, fr('lily', 0.7), SEAT, (-1.25, 1.7), R(-90), Head=(-10, -30, 0)); face(lily, fr('lily', 0.7), 'uneasy')
    # L08 Mom's hand on Lily's shoulder, pulling her back
    at(mom, fr('pull'), (-1.3, 2.45, 0.1), R(180)); face(mom, fr('pull'), 'scared')
    pose(mom, fr('pull'), Head=(10, 0, 0), Upperarm_L=(62, 0, -6))
    sit(lily, fr('pull'), SEAT, (-1.25, 1.7), R(-90), Head=(0, 40, 0)); face(lily, fr('pull'), 'scared')
    # L11 the reveal: arms too long, smiling; Lily turns and sees
    at(mom, fr('arms'), (-1.3, 2.45, 0.1), R(180)); face(mom, fr('arms'), 'smile')
    pose(mom, fr('arms'), Head=(-4, 0, 9), Upperarm_L=(48, 0, 4), Upperarm_R=(48, 0, -4))
    long_arms(mom, fr('arms'), 1.6)
    mom.rig.scale = mom.rig.scale * 1.07
    sit(lily, fr('arms'), SEAT, (-1.25, 1.7), R(-90), Head=(0, -40, 0)); face(lily, fr('arms'), 'uneasy')
    sit(lily, fr('lily_sees'), SEAT, (-1.25, 1.7), R(-90), Head=(-6, 70, 0), Upperarm_L=(30, 0, 14)); face(lily, fr('lily_sees'), 'terrified')
    # L13 her smile never moves; L15 she laughs (head back, shaking) and Lily is gone
    pose(mom, fr('smile'), Head=(-2, 0, 10), Upperarm_L=(55, 0, 4), Upperarm_R=(55, 0, -4))
    park_off(lily, fr('laugh'))
    face(mom, fr('laugh'), 'smile')
    tremble(mom, fr('laugh'), END, dict(Head=(20, 0, 6), Upperarm_L=(60, 0, 10), Upperarm_R=(60, 0, -10)), 2.2, every=2)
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
