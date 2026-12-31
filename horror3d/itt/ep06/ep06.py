"""EP06 "Wave Back" (FAST PRODUCTION MODE, owner brief 2026-12-31): 16 lines, ~46 s, places ST / KT only.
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
import bpy, hz, softgb as G, ashwood as A, town as TW, shotkit as SK, entity as EN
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
# v8: every character shot is framed with lib/shotkit.py FROM the planned head position (eye level, 35-65 mm)
SH = []


def shot(key, frac, place, p0, t0, p1=None, t1=None, lens=40, roll=0.0, tag=''):
    SH.append(dict(key=key, frac=frac, place=place, p0=p0, t0=t0, p1=p1 or p0, t1=t1 or t0, lens=lens, roll=roll, tag=tag))


def ks(key, frac, place, spec, roll=0.0, tag=''):
    p0, t0, p1, t1, lens = spec
    shot(key, frac, place, p0, t0, p1, t1, lens, roll, tag)


Z0 = 0.14
THEO = (3.0, -0.4, Z0); HALE = (2.0, -8.9, Z0)
TH_H, TH_M = SK.head_of('theo', THEO); HA_H, HA_M = SK.head_of('rman', HALE)
LILY_CURB = (0.35, 0.1, Z0); LI_H, LI_M = SK.head_of('kid', LILY_CURB)
BG = (('rwoman', (-0.4, -8.9, Z0), 0.0), ('rboy', (4.6, -8.9, Z0), 0.0), ('rgran', (12.9, 4.6, 0.5), math.radians(180)),
      ('rgirl', (6.6, -8.9, Z0), 0.0))
# kitchen: Lily and Mom face each other between the table and the counter, cheated out 35 deg toward the camera side
KL = (0.9, 2.6, 0.1); KM = (0.2, 2.6, 0.1); COPY = (-0.3, 4.45, 0.6)      # the double stands off the window mullion/transom
KL_RZ, KM_RZ = math.radians(125), math.radians(-125)
KL_H, KL_M = SK.head_of('kid', KL); KM_H, KM_M = SK.head_of('mom', KM); CO_H, _ = SK.head_of('kid', COPY)
R_ = math.radians
ks('L01', 0.0, 'ST', SK.frame('MCU', TH_H, R_(180), side=28, head_m=TH_M), roll=-2, tag='hook')
ks('L01', 0.42, 'ST', SK.ots(TH_H, R_(180), HA_H, kind='MCU', shoulder=-0.45, back=1.3, lens=65), roll=1.5, tag='hale_waves')
ks('L01', 0.8, 'ST', SK.frame('MS', TH_H, R_(180), side=28, head_m=TH_M), roll=-2, tag='gone')
ks('L02', 0.0, 'ST', SK.wide((2.5, -8.9, 1.2), 95, dist=9.0, height=1.5, lens=30), tag='street')
ks('L03', 0.0, 'ST', SK.frame('MCU', SK.head_of('rgran', BG[2][1])[0], BG[2][2], side=22, head_m=0.45), roll=1, tag='porch')
ks('L04', 0.0, 'KT', SK.two_shot(KL_H, KM_H, side=1, dist=2.0, lens=36), tag='practice')
ks('L04', 0.55, 'KT', SK.frame('CU', KL_H, KL_RZ, side=15, head_m=KL_M), roll=-1.5, tag='eyes_down')
ks('L05', 0.0, 'ST', SK.frame('MS', LI_H, R_(180), side=18, head_m=LI_M), tag='bins')
ks('L06', 0.0, 'ST', SK.ots(LI_H, R_(180), HA_H, kind='MCU', shoulder=-0.45, back=1.45, lens=65), roll=1, tag='sees_hale')
ks('L07', 0.0, 'ST', SK.frame('CU', HA_H, 0.0, side=12, head_m=HA_M), roll=-2, tag='too_wide')
ks('L08', 0.0, 'ST', SK.frame('MS', HA_H, 0.0, side=-22, head_m=HA_M), roll=1.5, tag='raises')
ks('L09', 0.0, 'ST', SK.wide((3.0, -8.9, 1.2), 42, dist=7.8, height=1.4, lens=28), tag='all_raise')
ks('L10', 0.0, 'ST', SK.frame('MCU', LI_H, R_(180), side=-20, head_m=LI_M), roll=2, tag='hands_down')
ks('L10', 0.6, 'ST', ((0.9, 6.4, 1.7), (0.35, 2.2, 1.1), (0.9, 6.35, 1.7), (0.35, 3.2, 1.2), 38), tag='runs')
ks('L11', 0.0, 'KT', SK.two_shot(KL_H, KM_H, side=1, dist=2.3, lens=36), roll=1, tag='wrists')
ks('L12', 0.0, 'KT', SK.frame('MCU', KM_H, KM_RZ, side=-12, head_m=KM_M), roll=-1, tag='good_girl')
ks('L13', 0.0, 'KT', SK.frame('MCU', KM_H, KM_RZ, side=-38, head_m=KM_M, lens=50), roll=2, tag='looks_past')
shot('L14', 0.0, 'KT', (-0.25, 0.7, 1.45), (-0.3, 4.45, 1.62), (-0.25, 0.95, 1.47), (-0.3, 4.45, 1.66), 35, -1.5, 'reflection')
ks('L15', 0.0, 'KT', SK.frame('CU', CO_H, R_(180), side=0, head_m=KL_M), roll=2, tag='copy_cu')
ks('L16', 0.0, 'ST', SK.frame('MCU', TH_H, R_(180), side=28, head_m=TH_M), roll=-2, tag='end_loop')
# per-shot QC leads (v8): who must face camera / be big enough. OTS foregrounds and deliberate backs are not leads.
LEADS = {'hook': ('theo',), 'hale_waves': ('hale',), 'gone': (), 'street': (), 'porch': ('bg2',), 'practice': ('lily', 'mom'),
         'eyes_down': ('lily',), 'bins': ('lily',), 'sees_hale': ('hale',), 'too_wide': ('hale',), 'raises': ('hale',),
         'all_raise': (), 'hands_down': ('lily',), 'runs': ('lily',), 'wrists': ('lily', 'mom'), 'good_girl': ('mom',),
         'looks_past': ('mom',), 'reflection': ('copy',), 'copy_cu': ('copy',), 'end_loop': ('copy',)}
for s_ in SH:
    s_['lead'] = LEADS.get(s_['tag'], ())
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


def long_arms(a, f, k=1.6):   # (old episodes only; v8 entities use lib/entity.py)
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


def wave(a, f0, f1, side='R', base=None, every=7):
    """a slow wave: the upper arm high, swinging side to side every `every` frames"""
    b = dict(base or {})
    for i, f in enumerate(range(f0, f1 + 1, every)):
        b['Upperarm_' + side] = (165, 0, (-18 if i % 2 else 12) * (1 if side == 'R' else -1))
        pose(a, f, **b)


def build_ST():
    TW.street_extras(night=True)
    for nd in sc.world.node_tree.nodes:                        # night sky (story time): recolour the existing ramp
        if nd.type == 'VALTORGB':
            nd.color_ramp.elements[0].color = (0.2, 0.24, 0.5, 1); nd.color_ramp.elements[1].color = (0.03, 0.05, 0.2, 1)
    for t in ('sl', 'sl2', 'sl3'):
        D.objects[t + 'slbulb'].scale = (3.0, 2.2, 1.4)
    theo = spawn('theo', 'theo', THEO, R(180)); at(theo, 1, THEO, R(180))
    hale = spawn('hale', 'rman', HALE, 0.0); at(hale, 1, HALE, 0.0)
    lily = spawn('lily', 'kid', (0.35, 5.0, 0.5), R(180))
    copy = spawn('copy', 'kid', THEO, R(180))
    bg = TW.residents(spawn, at, face, n=4, spots=BG)
    eyes = {a.name: EN.glow_eyes(a) for a in [hale, copy] + bg}
    park_off(lily, 1); park_off(copy, 1)
    # HOOK: Theo waves back across the street; Hale's face goes hollow, eyes ignite, head snaps; Theo is simply gone
    face(theo, 1, 'smile'); wave(theo, 1, fr('hale_waves'))
    face(hale, 1, 'grin'); wave(hale, 1, fr('gone') - 1)
    EN.possess(hale, fr('hale_waves', 0.45), eyes['hale'], face, pose, base=dict(Upperarm_R=(165, 0, 12)), snap_to=(0, 0, 0), tilt=28)
    park_off(theo, fr('gone') + 4)
    # L02/L03: the street afterwards; the neighbours watch, hands at their sides
    for a in bg:
        face(a, 1, 'neutral'); pose(a, 1, Head=(-4, 0, 0))
    EN.eyes_on(eyes['hale'], fr('street'), False)
    face(hale, fr('street'), 'neutral'); pose(hale, fr('street'), Head=(2, 0, 0))
    hale.rig.keyframe_insert('scale', frame=fr('street'))
    EN.wrong_stand(bg[2], fr('porch'), fr('porch', 1.0), pose, base=dict(Head=(-4, 0, 0)), tilt_to=16)
    # L05: Lily walks the bins down the path to the curb
    walk(lily, fr('bins'), fr('bins', 1.0), (0.35, 3.2, 0.3), LILY_CURB); face(lily, fr('bins'), 'neutral')
    face(lily, fr('sees_hale'), 'uneasy'); pose(lily, fr('sees_hale'), Head=(-4, 0, 0))
    # L06-L08: Hale smiles too wide, raises his hand slowly
    face(hale, fr('sees_hale'), 'neutral'); face(hale, fr('too_wide'), 'grin')
    pose(hale, fr('too_wide'), Head=(0, 0, 6))
    pose(hale, fr('raises'), Head=(0, 0, 8)); pose(hale, fr('raises', 1.0), 'LINEAR', Head=(0, 0, 10), Upperarm_R=(165, 0, 10))
    # L09: every neighbour raises a hand, grins, and their eyes light one after another (the scare is the picture)
    for k, a in enumerate(bg + [hale]):
        b0 = dict(Head=(2, 0, 0)) if a is not hale else dict(Head=(0, 0, 10), Upperarm_R=(165, 0, 10))
        pose(a, fr('all_raise') + 2 * k, **b0)
        face(a, fr('all_raise') + 4 + 3 * k, 'grin')
        pose(a, fr('all_raise') + 10 + 3 * k, 'LINEAR', Head=(2, 0, 12), Upperarm_R=(165, 0, 10))
        EN.eyes_on(eyes[a.name], fr('all_raise') + 10 + 3 * k, True)
    # L10: hands down, eyes on the ground, then she runs
    at(lily, fr('hands_down'), LILY_CURB, R(180)); face(lily, fr('hands_down'), 'scared')
    pose(lily, fr('hands_down'), Head=(-10, 0, 0), Upperarm_L=(0, 0, 2), Upperarm_R=(0, 0, -2))
    face(lily, fr('hands_down', 0.6), 'terrified')
    walk(lily, fr('runs'), fr('runs', 1.0), (0.35, 0.6, Z0), (0.35, 4.6, 0.5), run=True)
    park_off(lily, fr('runs', 1.0) + 1)
    # L16 = the hook again with the new meaning: Lily's double stands where Theo stood and waves back for her
    at(copy, fr('end_loop'), THEO, R(180)); face(copy, fr('end_loop'), 'grin')
    wave(copy, fr('end_loop'), END - 16)
    EN.eyes_on(eyes['copy'], fr('end_loop') + 20, True)
    pose(copy, END - 15, Head=(0, 0, 0), Upperarm_R=(165, 0, 10)); pose(copy, END - 12, 'LINEAR', Head=(-6, -55, 8), Upperarm_R=(165, 0, 10))
    face(copy, END - 12, 'hollow')
    for a in bg:
        EN.eyes_on(eyes[a.name], fr('end_loop'), True); face(a, fr('end_loop'), 'grin')
        pose(a, fr('end_loop'), Head=(2, 0, 12), Upperarm_R=(165, 0, 10))


def build_KT():
    A.kitchen('k')
    hz.light('POINT', 'kpendant', (-0.4, 1.7, 2.1), 90, (1.0, 0.8, 0.55), size=0.25)
    hz.sphere('kshade', (-0.4, 1.7, 2.25), 0.22, hz.mat_emit('kshm', (1.0, 0.8, 0.55), 3.0), scale=(1, 1, 0.55))
    hz.light('AREA', 'kfront', (-0.4, -1.6, 1.8), 220, (1.0, 0.93, 0.86), size=3.0, rot=(R(80), 0, 0))
    lily = spawn('lily', 'kid', KL, KL_RZ); mom = spawn('mom', 'mom', KM, KM_RZ)
    copy = spawn('copy', 'kid', COPY, R(180))
    ceyes = EN.glow_eyes(copy)
    park_off(copy, 1)
    # L04 practice: hands down, eyes on the floor (Mom demonstrates, Lily copies)
    at(lily, 1, KL, KL_RZ); at(mom, 1, KM, KM_RZ)
    face(mom, 1, 'uneasy'); pose(mom, 1, Head=(-10, 0, 0), Upperarm_L=(0, 0, 2), Upperarm_R=(0, 0, -2))
    face(lily, 1, 'uneasy'); pose(lily, 1, Head=(-4, 0, 0), Upperarm_L=(12, 0, 6), Upperarm_R=(12, 0, -6))
    pose(lily, fr('eyes_down'), Head=(-10, 0, 0), Upperarm_L=(0, 0, 2), Upperarm_R=(0, 0, -2))
    # L11 Mom grabs her wrists; L12 relief; L13 she looks past Lily at the window
    face(mom, fr('wrists'), 'scared'); pose(mom, fr('wrists'), Head=(-14, 0, 0), Upperarm_L=(52, 0, 14), Upperarm_R=(52, 0, -14))
    face(lily, fr('wrists'), 'scared'); pose(lily, fr('wrists'), Head=(-6, 0, 0), Upperarm_L=(58, 0, -10), Upperarm_R=(58, 0, 10))
    face(mom, fr('good_girl'), 'smile'); pose(mom, fr('good_girl'), Head=(-2, 0, 5), Upperarm_L=(48, 0, 14), Upperarm_R=(48, 0, -14))
    face(mom, fr('looks_past'), 'uneasy'); pose(mom, fr('looks_past'), Head=(-4, 40, 0), Upperarm_L=(40, 0, 10), Upperarm_R=(40, 0, -10))
    face(mom, fr('looks_past', 0.6), 'terrified')
    # L14 the reflection waves at them from outside the window: too still, grinning, eyes lit; Lily turns
    at(copy, fr('reflection'), COPY, R(180)); face(copy, fr('reflection'), 'grin')
    wave(copy, fr('reflection'), fr('copy_cu', 1.0))
    EN.eyes_on(ceyes, fr('reflection') + 8, True)
    at(lily, fr('reflection'), KL, rz_to(KL, COPY)); face(lily, fr('reflection'), 'terrified')
    pose(lily, fr('reflection'), Head=(0, 0, 0), Upperarm_L=(0, 0, 2), Upperarm_R=(0, 0, -2))
    # L15 close on the double: the head rolls past natural, then the face goes hollow
    EN.wrong_stand(copy, fr('copy_cu'), fr('copy_cu', 0.7), pose, base=dict(Upperarm_R=(165, 0, 10)), tilt_to=30)
    face(copy, fr('copy_cu', 0.7), 'hollow')
    park_off(copy, fr('copy_cu', 1.0) + 1)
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
