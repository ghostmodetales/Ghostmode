"""EP01 remake "The Guest" (owner brief 2027-01-01: the approved R6 look, premium refinements). 32 lines, 84 s.
Places ST (porch/street, golden dusk), PS (Mr. Pell's photo shop), BR (Lily's bedroom, night), KT (kitchen, morning).
In-story photos are REAL renders of the porch: PHOTO shots are single frames after the story (END_STORY < f <= END),
rendered by the player and aged by photos.py into assets/ph_*.png, which the shop/bedroom/kitchen prints then show.
Build order: ST -> photos.py ST -> PS, KT, BR -> photos.py BR -> BR again (the photo slid under the door)."""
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
import bpy, hz, softgb as G, ashwood as A, town as TW, shotkit as SK, entity as EN, acting as AC
from mathutils import Vector, Quaternion
if PLACE != 'ST':
    hz.new_scene(spp=14, look='AgX - Punchy', exposure={'KT': 0.4, 'BR': 0.6, 'PS': 0.5}[PLACE])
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


END_STORY = F(t_('L32', 1.0) + 0.9)
PHOTO_F0 = END_STORY + 20
END = PHOTO_F0 + 40          # story + the photo stills (see PHOTOS)


def rz_to(src, dst):
    """rig rotation that faces from src toward dst (rest pose faces +Y)"""
    return math.atan2(-(dst[0] - src[0]), dst[1] - src[1])


# ================================================================ shot list (key, frac, place, p0, t0, p1, t1, lens, roll, tag)
SH = []


def shot(key, frac, place, p0, t0, p1=None, t1=None, lens=40, roll=0.0, tag=''):
    SH.append(dict(key=key, frac=frac, place=place, p0=p0, t0=t0, p1=p1 or p0, t1=t1 or t0, lens=lens, roll=roll, tag=tag))


def ks(key, frac, place, spec, roll=0.0, tag=''):
    p0, t0, p1, t1, lens = spec
    shot(key, frac, place, p0, t0, p1, t1, lens, roll, tag)


R_ = math.radians
Z0 = 0.14
# ---- ST: Lily's porch (deck top z 0.5, steps y 4.47-4.75), the photo camera stands on the path
LP = (0.0, 5.7, 0.5); LI_H, LI_M = SK.head_of('kid', LP)
MOMP = (0.3, 1.0, Z0); MO_H, MO_M = SK.head_of('mom', MOMP)
DADP = (1.25, 1.3, Z0); DA_H, DA_M = SK.head_of('dad', DADP); DAD_RZ = R_(22)
PH_CAM = ((0.3, 0.9, 1.35), (-1.2, 5.1, 1.0), (0.3, 0.9, 1.35), (-1.2, 5.1, 1.0), 22)      # the birthday-photo camera
GSP = {8: (-2.8, 4.75, Z0), 9: (-1.9, 4.1, Z0), 10: (-1.15, 3.0, Z0), 11: (-0.72, 4.45, 0.21)}   # the Guest, closer every year
AGE = {8: 0.2, 9: 0.215, 10: 0.228, 11: 0.24, 12: 0.254}
G_H, G_M = SK.head_of('guest', GSP[8])


def rz_to(src, dst):
    return math.atan2(-(dst[0] - src[0]), dst[1] - src[1])


CAMXY = (0.3, 0.9)
# ---- PS: the photo shop (counter y 1.65-2.35, top z 1.045; lightbox at x -0.6)
PELL = (0.2, 2.75, 0.0); PE_H, PE_M = SK.head_of('pell', PELL)
PB = (1.1, 2.72, 0.0); PB_H, _ = SK.head_of('pell', PB)
LPS = (-0.1, 1.05, 0.0); LS_H, LS_M = SK.head_of('kid', LPS)
CARD = {8: (-1.95, 1.9, 1.048), 9: (-1.5, 1.93, 1.048), 10: (-1.05, 1.9, 1.048), 11: (-0.6, 2.0, 1.078),
        12: (-0.15, 1.86, 1.048), 87: (0.45, 1.9, 1.048)}


def over(c, back=0.42, up=0.55, lens=40, push=0.1, dx=0.0):
    x, y, z = c
    return ((x + dx, y - back, z + up), (x, y, z), (x + dx * 0.3, y - back * (1 - push), z + up * (1 - push)), (x, y, z), lens)


# ---- BR: bed along the left wall (x -2..0, y 2.55-3.65, mattress top 0.55); door in the right wall at y 1.0
LB_LIE = (-0.47, 3.1, 0.76); LB_SIT = (-1.45, 3.1); LBS_H = (-1.45, 3.1, 0.62 + 3.1 * 0.254); GBR = (1.6, 3.2, 0.0); GB_H, _ = SK.head_of('guest', GBR)
GBR2 = (0.42, 2.78, 0.0)
# ---- KT: fridge front y 3.3 (x 1.33-2.18); table at (-0.4, 1.7)
FCARD = (1.62, 3.285, 1.45)
KG = (-0.4, 2.55); KMOM = (-1.25, 1.7); KM_RZ = rz_to(KMOM, KG)
KM_H, KM_M = (KMOM[0], KMOM[1], 0.475 + 3.1 * 0.3), 1.24 * 0.3
KG_H = (KG[0], KG[1], 0.475 + 3.1 * 0.254)
LK = (1.15, 1.35, 0.0); LK_RZ = rz_to(LK, (-0.8, 2.1)); LK_H, LK_M = SK.head_of('kid', LK)

# L01 hook: the birthday photo itself (the POV of the camera) - Lily on the porch, the Guest by the trees
ks('L01', 0.0, 'ST', ((0.3, 0.9, 1.35), (-1.2, 5.1, 1.0), (0.24, 1.25, 1.33), (-1.2, 5.1, 1.0), 22), tag='hook')
ks('L01', 0.3, 'ST', SK.frame('CU', LI_H, R_(180), side=14, head_m=LI_M), roll=-1.5, tag='lily_cu')
ks('L01', 0.62, 'ST', SK.frame('MCU', G_H, rz_to(GSP[8], CAMXY), side=-18, head_m=G_M, lens=55), roll=2.5, tag='guest_snap')
# L02-L08 the photo shop
ks('L02', 0.0, 'PS', ((0.0, 0.35, 1.6), (0.15, 4.9, 1.6), (0.0, 0.75, 1.6), (0.15, 4.9, 1.6), 26), tag='wall')
ks('L02', 0.55, 'PS', ((0.33, 3.55, 1.44), (0.33, 4.93, 1.42), (0.33, 3.85, 1.43), (0.33, 4.93, 1.42), 45), roll=1, tag='wall_cu')
ks('L03', 0.0, 'PS', SK.frame('MCU', PE_H, R_(180), side=-22, head_m=PE_M, lens=40), tag='pell_loupe')
ks('L03', 0.55, 'PS', over(CARD[11], 0.38, 0.62, 40, 0.14), tag='guest_print')
ks('L04', 0.0, 'PS', ((-1.25, 2.55, 1.95), (-2.96, 2.9, 2.05), (-1.55, 2.62, 1.98), (-2.96, 2.9, 2.05), 35), tag='rules')
ks('L05', 0.0, 'PS', SK.frame('MCU', LS_H, 0.0, side=-28, head_m=LS_M, lens=38), roll=-1, tag='lily_listen')
ks('L06', 0.0, 'PS', SK.frame('MCU', PE_H, R_(180), side=24, head_m=PE_M, lens=42), roll=1.5, tag='pell_warn')
ks('L07', 0.0, 'PS', ((-2.0, 2.78, 1.86), (-2.96, 2.9, 1.9), (-2.3, 2.82, 1.88), (-2.96, 2.9, 1.9), 45), roll=-2, tag='rules_red')
ks('L08', 0.0, 'PS', ((0.1, 0.8, 1.6), (1.15, 2.45, 1.35), (0.18, 0.95, 1.58), (1.15, 2.45, 1.35), 30), tag='pell_burn')
ks('L08', 0.6, 'PS', ((0.86, 1.28, 1.66), (1.2, 2.02, 1.52), (0.92, 1.4, 1.63), (1.2, 2.02, 1.52), 42), roll=2, tag='burn_cu')
# L09 memory: every birthday, one photo on the porch
ks('L09', 0.0, 'ST', SK.wide((0.0, 4.2, 0.9), -74, dist=6.4, height=1.55, lens=26), tag='porch_bday')
ks('L09', 0.6, 'ST', SK.frame('MCU', MO_H, 0.0, side=26, head_m=MO_M, lens=42), roll=1, tag='mom_cam')
# L10-L13 the four prints, the Guest closer in each (shop counter)
ks('L10', 0.0, 'PS', over(CARD[8], 0.4, 0.55, 40, 0.1), tag='p8')
ks('L11', 0.0, 'PS', over(CARD[9], 0.4, 0.52, 40, 0.05, dx=-0.12), roll=3, tag='p9')
ks('L12', 0.0, 'PS', over(CARD[10], 0.36, 0.5, 42, 0.12), roll=-3, tag='p10')
ks('L13', 0.0, 'PS', over(CARD[11], 0.34, 0.46, 45, 0.22), tag='p11')
# L14-L16 twelve
ks('L14', 0.0, 'ST', SK.frame('MCU', LI_H, R_(180), side=-20, head_m=LI_M, lens=42), tag='twelve')
ks('L15', 0.0, 'ST', SK.frame('MCU', MO_H, 0.0, side=-24, head_m=MO_M, lens=42), roll=-1, tag='mom_hes')
ks('L15', 0.52, 'ST', SK.frame('MCU', DA_H, DAD_RZ, side=-28, head_m=DA_M, lens=42), roll=1, tag='dad_ins')
ks('L16', 0.0, 'ST', PH_CAM, tag='flash12')
ks('L16', 0.5, 'PS', over(CARD[12], 0.36, 0.5, 42, 0.16), tag='card12')
# L17-L20 Mr. Pell
ks('L17', 0.0, 'PS', SK.ots(PE_H, R_(180), LS_H, kind='MCU', shoulder=0.42, back=1.0, lens=40), tag='ps_two')
ks('L17', 0.6, 'PS', SK.frame('CU', PE_H, R_(180), side=-14, head_m=PE_M, lens=48), tag='pell_grave')
ks('L18', 0.0, 'PS', SK.frame('MCU', PE_H, R_(180), side=-30, head_m=PE_M, lens=42), roll=-1.5, tag='pell_talk')
ks('L18', 0.55, 'PS', SK.frame('CU', LS_H, 0.0, side=22, head_m=LS_M, lens=46), roll=1.5, tag='lily_fear')
ks('L19', 0.0, 'PS', over(CARD[87], 0.42, 0.58, 40, 0.08), tag='card87')
ks('L19', 0.55, 'PS', over(CARD[87], 0.3, 0.42, 45, 0.15), roll=2, tag='card87_push')
ks('L20', 0.0, 'PS', SK.frame('MCU', PE_H, R_(180), side=36, head_m=PE_M, lens=44), roll=2, tag='pell_dark')
ks('L20', 0.5, 'PS', SK.frame('CU', LS_H, 0.0, side=-16, head_m=LS_M, lens=48), roll=-2, tag='lily_shock')
# L21-L25 that night
ks('L21', 0.0, 'BR', SK.frame('MCU', LBS_H, R_(-90), side=-30, head_m=0.315, lens=40), roll=-3, tag='br_awake')
ks('L22', 0.0, 'BR', ((1.05, 1.5, 0.2), (2.0, 1.0, 0.05), (1.2, 1.42, 0.17), (2.0, 1.0, 0.05), 30), roll=2, tag='door_gap')
ks('L23', 0.0, 'BR', ((1.52, 0.72, 0.58), (1.52, 1.0, 0.0), (1.52, 0.82, 0.46), (1.52, 1.0, 0.0), 40), tag='sleep_card')
ks('L23', 0.55, 'BR', ((1.72, 4.25, 2.15), (-1.3, 3.1, 0.9), (1.66, 4.18, 2.12), (-1.3, 3.1, 0.9), 26), roll=-4, tag='corner_pov')
ks('L24', 0.0, 'BR', ((0.9, 1.2, 1.2), (-0.6, 3.15, 1.0), (0.75, 1.45, 1.18), (-0.6, 3.15, 1.0), 30), tag='dont_look')
ks('L24', 0.55, 'BR', ((-0.2, 2.0, 1.55), GB_H, (-0.05, 2.15, 1.58), GB_H, 40), roll=-3, tag='guest_corner')
ks('L25', 0.0, 'BR', SK.frame('MCU', LBS_H, R_(-90), side=-25, head_m=0.315, lens=45), roll=2, tag='no_look')
# L26-L30 the morning
ks('L26', 0.0, 'KT', ((-1.75, 0.25, 1.6), (1.0, 2.9, 1.15), (-1.6, 0.45, 1.6), (1.0, 2.9, 1.15), 26), tag='kt_morning')
ks('L26', 0.6, 'KT', ((1.5, 2.2, 1.5), FCARD, (1.55, 2.55, 1.47), FCARD, 40), tag='fridge_push')
ks('L27', 0.0, 'KT', ((1.62, 2.72, 1.45), FCARD, (1.62, 2.82, 1.45), FCARD, 45), tag='fam_card')
ks('L28', 0.0, 'KT', ((1.68, 2.98, 1.44), (1.68, 3.285, 1.43), (1.68, 3.05, 1.44), (1.68, 3.285, 1.43), 50), tag='no_face')
ks('L29', 0.0, 'KT', ((0.3, 0.3, 1.35), (-0.8, 2.2, 1.05), (0.25, 0.45, 1.35), (-0.8, 2.2, 1.05), 32), tag='mom_table')
ks('L29', 0.6, 'KT', SK.frame('CU', KG_H, R_(180), side=12, head_m=0.315, lens=48), roll=-2, tag='faceless_cu')
ks('L30', 0.0, 'KT', SK.frame('CU', LK_H, LK_RZ, side=-22, head_m=LK_M, lens=46), roll=3, tag='lily_scream')
ks('L30', 0.5, 'KT', SK.ots(LK_H, LK_RZ, KM_H, kind='MCU', shoulder=0.55, back=0.75, lens=45), roll=-1, tag='through_me')
# L31-L32 the new photo: the same composition as frame 1, and the extra person is Lily
ks('L31', 0.0, 'ST', ((0.3, 0.9, 1.35), (-1.2, 5.1, 1.0), (0.24, 1.25, 1.33), (-1.2, 5.1, 1.0), 22), tag='final')
L8_H, L8_M = SK.head_of('kid', GSP[8])
ks('L32', 0.0, 'ST', SK.frame('MCU', L8_H, rz_to(GSP[8], CAMXY), side=-14, head_m=L8_M, lens=46), roll=2, tag='its_me')
LEADS = {'lily_cu': ('lily',), 'guest_snap': ('guest',), 'pell_loupe': ('pell',), 'lily_listen': ('lily',), 'pell_warn': ('pell',),
         'pell_burn': ('pell',), 'mom_cam': ('mom',), 'twelve': ('lily',), 'mom_hes': ('mom',), 'dad_ins': ('dad',),
         'ps_two': ('lily',), 'pell_grave': ('pell',), 'pell_talk': ('pell',), 'lily_fear': ('lily',), 'pell_dark': ('pell',),
         'lily_shock': ('lily',), 'dont_look': ('lily',), 'guest_corner': ('guest',), 'no_look': ('lily',), 'corner_pov': ('lily',), 'br_awake': ('lily',),
         'mom_table': ('mom',), 'lily_scream': ('lily',), 'through_me': ('mom',), 'its_me': ('lily',)}
for s_ in SH:
    s_['lead'] = LEADS.get(s_['tag'], ())
for i, s in enumerate(SH):
    s['f0'] = F(t_(s['key'], s['frac']) - (0.08 if s['frac'] == 0 else 0.0)) if i else 1
for i, s in enumerate(SH):
    s['f1'] = SH[i + 1]['f0'] - 1 if i + 1 < len(SH) else END_STORY
    s['i'] = i
# ---- PHOTOS: single frames after the story (rendered, then aged by photos.py into assets/ph_<tag>.png)
PHOTOS = ['ph8', 'ph9', 'ph10', 'ph11', 'ph12', 'ph87', 'phfam', 'phsleep']
for k, tag in enumerate(PHOTOS):
    f = PHOTO_F0 + 4 * k
    spec = ((1.55, 3.05, 2.05), (-1.55, 3.1, 0.7), (1.55, 3.05, 2.05), (-1.55, 3.1, 0.7), 24) if tag == 'phsleep' else PH_CAM
    shot('L32', 0.0, 'BR' if tag == 'phsleep' else 'ST', *spec[:4], lens=spec[4], tag=tag)
    SH[-1].update(f0=f, f1=f, i=len(SH) - 1, lead=())
PHF = {s['tag']: s['f0'] for s in SH if s['tag'] in PHOTOS}
MINE = [s for s in SH if s['place'] == PLACE]
BYTAG = {s['tag']: s for s in SH}


def fr(tag, frac=0.0):
    s = BYTAG[tag]
    return int(round(s['f0'] + frac * (s['f1'] - s['f0'])))


ASSETS = os.path.join(HERE, 'assets')


def ph(tag):
    """an aged in-story photo (photos.py); a grey placeholder until it exists (first build of a place)"""
    p = os.path.join(ASSETS, 'ph_%s.png' % tag)
    if not os.path.exists(p):
        os.makedirs(ASSETS, exist_ok=True)
        from PIL import Image
        Image.new('RGB', (600, 800), (128, 124, 118)).save(p)
    return p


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



# ================================================================ EP01r helpers (on top of the shared EP helpers above)
def long_limbs(a, k=1.32):
    """the Guest is slightly wrong: arms too long (pose-bone scale along the bone, recorded by rigidify)"""
    for b in ('Upperarm.L', 'Upperarm.R'):
        pb = a.rig.pose.bones[b]
        pb.scale = (1, k, 1); pb.keyframe_insert('scale', frame=1)


def scale_key(a, f, stud):
    a.rig.scale = (stud, stud, stud); a.rig.keyframe_insert('scale', frame=f)


def vis_tree(root, spans):
    TW.vis([root] + list(root.children_recursive), spans)


def shot_span(*tags):
    return [(BYTAG[t]['f0'], BYTAG[t]['f1']) for t in tags]


def flash(light, f, peak=900):
    ld = light.data
    for df, e in ((-1, 0), (0, peak), (2, peak * 0.35), (5, 0)):
        ld.energy = e; ld.keyframe_insert('energy', frame=f + df)


def pfr(tag):
    return PHF[tag]


def boo(name, loc, rz=0.0, h=0.22):
    return hz.ghost_mascot(name, loc, height=h, rot_z=rz)


def react(a, f, name, base=None, hold=None):
    return AC.react(pose, face, a, f, name, base=base, hold=hold)


def lie_key(a, f, loc):
    """lying on the back, head toward -X, face up (rig rest: up +Z, face +Y)"""
    a.rig.location = loc; a.rig.keyframe_insert('location', frame=f)
    a.rig.rotation_euler = (R(90), 0, R(-90)); a.rig.keyframe_insert('rotation_euler', frame=f)


def rot_reset(a, f, rz):
    a.rig.rotation_euler = (0, 0, rz); a.rig.keyframe_insert('rotation_euler', frame=f)


def build_ST():
    TW.street_extras(night=False)
    A.game_tree('gtr1', (-3.9, 7.3, Z0), h=4.4, kind='round', seed=5)
    A.game_tree('gtr2', (-4.2, 4.6, Z0), h=3.8, kind='pine', seed=6)
    pk = hz.mat('picket', (0.93, 0.92, 0.88), 0.6)                       # the fence he stood by at nine
    for i in range(9):
        hz.cube('pk%d' % i, (-3.0 + i * 0.2, 4.4, 0.5), (0.09, 0.04, 0.78), pk, bevel=0.01)
    for z in (0.3, 0.72):
        hz.cube('pkr%g' % z, (-2.2, 4.43, z), (1.8, 0.03, 0.07), pk)
    fl = hz.light('POINT', 'flash', (0.3, 1.05, 1.4), 0, (1.0, 0.97, 0.92), 0.05)
    lily = spawn('lily', 'kid', LP, R(180)); at(lily, 1, LP, R(180))
    guest = spawn('guest', 'guest', GSP[8], rz_to(GSP[8], CAMXY)); at(guest, 1, GSP[8], rz_to(GSP[8], CAMXY))
    mom = spawn('mom', 'mom', MOMP, 0.0); dad = spawn('dad', 'dad', DADP, DAD_RZ)
    copy = spawn('copy', 'kid', LP, R(180))
    fam = [spawn('f87m', 'rman', (0.42, 5.85, 0.5), R(180)), spawn('f87w', 'rwoman', (-0.6, 5.85, 0.5), R(180)),
           spawn('f87g', 'rgirl', (0.0, 5.6, 0.5), R(180))]
    geyes = EN.glow_eyes(guest); long_limbs(guest)
    leyes = EN.glow_eyes(lily)
    for a in (mom, dad, copy) + tuple(fam):
        park_off(a, 1)
    face(lily, 1, 'smile'); face(guest, 1, 'grin')
    pose(lily, 1, Upperarm_L=(0, 0, 8), Upperarm_R=(0, 0, -8))
    # HOOK (L01): the birthday photo is taken (flash on f1), the Guest by the trees; Lily's smile drops; his head snaps
    flash(fl, 2)
    face(lily, fr('lily_cu') - 2, 'uneasy'); react(lily, fr('lily_cu', 0.35), 'freeze')
    pose(guest, 1, Head=(0, 0, 0)); pose(guest, fr('guest_snap', 0.3), 'LINEAR', Head=(0, 0, 0))
    pose(guest, fr('guest_snap', 0.3) + 3, 'LINEAR', Head=(-6, 0, 26))
    EN.eyes_on(geyes, fr('guest_snap', 0.3) + 1, True)
    face(guest, fr('guest_snap', 0.3) + 1, 'void')
    park_off(guest, fr('guest_snap', 1.0) + 1)
    park_off(lily, fr('guest_snap', 1.0) + 1)
    # L09: Mom on the path with the camera, Lily on the porch (the ritual)
    at(lily, fr('porch_bday'), LP, R(180)); face(lily, fr('porch_bday'), 'smile'); pose(lily, fr('porch_bday'))
    at(mom, fr('porch_bday'), MOMP, 0.0); face(mom, fr('porch_bday'), 'smile')
    pose(mom, fr('porch_bday'), Head=(4, 0, 0), Upperarm_L=(95, 0, -22), Upperarm_R=(95, 0, 22))
    park_off(mom, fr('mom_cam', 1.0) + 1); park_off(lily, fr('mom_cam', 1.0) + 1)
    # L14-L16: twelve. Lily alone, Mom hesitates, Dad insists, the flash: nobody at the trees
    at(lily, fr('twelve'), LP, R(180)); face(lily, fr('twelve'), 'uneasy'); pose(lily, fr('twelve'), Head=(-4, 0, 3))
    pose(lily, fr('twelve', 1.0), Head=(-2, 0, -3))
    at(mom, fr('mom_hes'), MOMP, 0.0); face(mom, fr('mom_hes'), 'scared')
    pose(mom, fr('mom_hes'), Head=(-8, 0, 0), Upperarm_L=(40, 0, -10), Upperarm_R=(40, 0, 10))
    at(dad, fr('mom_hes'), DADP, DAD_RZ); face(dad, fr('dad_ins'), 'uneasy')
    pose(dad, fr('dad_ins'), Head=(2, 0, -4), Upperarm_R=(70, 0, -18))
    pose(mom, fr('flash12'), Head=(4, 0, 0), Upperarm_L=(95, 0, -22), Upperarm_R=(95, 0, 22))
    face(lily, fr('flash12'), 'smile'); pose(lily, fr('flash12'))
    flash(fl, fr('flash12', 0.15))
    park_off(mom, fr('flash12')); park_off(dad, fr('flash12'))
    for a in (lily, mom, dad):
        park_off(a, fr('flash12', 1.0) + 1)
    # L31/L32: the new family photo. The faceless girl in Lily's hoodie holds Boo; Lily stands where the Guest stood
    fin = fr('final')
    at(copy, fin, LP, R(180)); face(copy, fin, 'blank'); pose(copy, fin, Upperarm_L=(55, 0, -16), Upperarm_R=(55, 0, 16))
    at(mom, fin, (-0.6, 5.9, 0.5), R(180)); face(mom, fin, 'smile'); pose(mom, fin, Upperarm_R=(20, 0, 20))
    at(dad, fin, (0.42, 5.9, 0.5), R(180)); face(dad, fin, 'smile'); pose(dad, fin, Upperarm_L=(20, 0, -20))
    bo = boo('boo', (0.0, 5.42, 1.02), R(180), 0.2)
    vis_tree(bo, [(fin, END_STORY), (pfr('phfam'), pfr('phfam'))])
    L8 = (GSP[8][0], GSP[8][1], Z0)
    at(lily, fin, L8, rz_to(L8, CAMXY)); face(lily, fin, 'terrified')
    pose(lily, fin, Head=(-3, 0, 0), Upperarm_L=(10, 0, 6), Upperarm_R=(10, 0, -6))
    flash(fl, fin + 3)
    react(lily, fr('its_me', 0.05), 'panic')
    tremble(lily, fr('its_me', 0.35), END_STORY - 14, REACT_P['panic'], amp=1.5)
    # final 0.5 s: the flash, and she wears HIS smile now; eyes lit
    flash(fl, END_STORY - 13, 1200)
    face(lily, END_STORY - 12, 'grin'); EN.eyes_on(leyes, END_STORY - 12, True)
    pose(lily, END_STORY - 12, 'LINEAR', Head=(-4, 0, 0)); pose(lily, END_STORY - 9, 'LINEAR', Head=(-6, 0, 24))
    EN.eyes_on(leyes, END_STORY + 1, False)
    # ---- the in-story PHOTOS (single frames after the story)
    for a in (copy, mom, dad, lily, guest):
        park_off(a, END_STORY + 1)
    for k, age in enumerate((8, 9, 10, 11, 12)):
        f = pfr('ph%d' % age)
        at(lily, f, LP, R(180)); scale_key(lily, f, AGE[age]); face(lily, f, 'smile')
        pose(lily, f, Upperarm_L=(0, 0, 8 + k), Upperarm_R=(0, 0, -8 - k))
        if age < 12:
            at(guest, f, GSP[age], rz_to(GSP[age], CAMXY)); face(guest, f, 'grin'); pose(guest, f, Head=(0, 0, 4 * k))
        else:
            park_off(guest, f)
        EN.eyes_on(geyes, f, False)
    scale_key(lily, 1, AGE[12]); scale_key(lily, pfr('ph12') + 1, AGE[12])
    f = pfr('ph87')
    park_off(lily, f); park_off(guest, f)
    for a, loc in zip(fam, ((0.42, 5.85, 0.5), (-0.6, 5.85, 0.5), (0.0, 5.6, 0.5))):
        at(a, f, loc, R(180)); face(a, f, 'smile'); pose(a, f)
        park_off(a, f + 1)
    f = pfr('phfam')
    at(copy, f, LP, R(180)); face(copy, f, 'blank'); pose(copy, f, Upperarm_L=(55, 0, -16), Upperarm_R=(55, 0, 16))
    at(mom, f, (-0.6, 5.9, 0.5), R(180)); face(mom, f, 'smile'); pose(mom, f, Upperarm_R=(20, 0, 20))
    at(dad, f, (0.42, 5.9, 0.5), R(180)); face(dad, f, 'smile'); pose(dad, f, Upperarm_L=(20, 0, -20))
    at(lily, f, GSP[8], rz_to(GSP[8], CAMXY)); face(lily, f, 'scared'); pose(lily, f)
    for a in (copy, mom, dad, lily):
        park_off(a, f + 1)
    flash(fl, pfr('ph8') - 1, 0)
    for fc in hz._fcurves(lily.rig.animation_data.action):
        if fc.data_path == 'scale':
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'


REACT_P = {k: v[0] for k, v in AC.REACT.items()}


def rules_board():
    bm = hz.mat('rboard', (0.1, 0.08, 0.06), 0.7)
    hz.cube('rulesb', (-2.975, 2.9, 2.05), (0.03, 1.3, 0.86), bm, bevel=0.01)
    paper = hz.mat('rpaper', (0.92, 0.88, 0.76), 0.8)
    hz.cube('rulesp', (-2.955, 2.9, 2.05), (0.01, 1.18, 0.74), paper)
    ink = hz.mat('rink', (0.08, 0.05, 0.04), 0.6); red = hz.mat('rred', (0.62, 0.04, 0.03), 0.5)
    rot = (R(90), 0, R(90))
    A.text('rt0', 'THE RULES', (-2.948, 2.9, 2.3), 0.13, red, rot=rot, font=A.font('Oswald-Bold'))
    for i, t in enumerate(('1. NO PHOTOS AFTER DARK', '2. NEVER LOOK FOR HIM', '    IN THE ROOM', '3. NEVER LET HIM REACH', '    THE FRONT')):
        A.text('rt%d' % (i + 1), t, (-2.948, 2.9, 2.14 - i * 0.105), 0.068, ink, rot=rot, font=A.font('Oswald-Bold'))


def build_PS():
    imgs = [ph('ph8'), ph('ph9'), ph('ph11'), ph('ph10'), ph('ph87'), ph('ph12')]
    S = A.photo_shop('s', imgs)
    rules_board()
    hz.cube('sfrontw', (0.0, -0.06, 1.4), (6.0, 0.1, 2.8), D.materials['swp'])
    hz.cube('sshopwin', (-1.2, 0.0, 1.5), (1.8, 0.02, 1.1), hz.mat_emit('sshopwm', (0.55, 0.65, 0.95), 1.6))
    hz.light('AREA', 'sfront', (0.0, 0.2, 2.4), 160, (1.0, 0.86, 0.7), size=3.0, rot=(R(70), 0, 0))
    for k, c in CARD.items():
        img = ph({8: 'ph8', 9: 'ph9', 10: 'ph10', 11: 'ph11', 12: 'ph12', 87: 'ph87'}[k])
        A.print_card('card%d' % k, img, c, w=0.2, rot=(0, 0, R((k * 37) % 7 - 3)), paper=(0.95, 0.93, 0.88))
    burn = A.print_card('burnc', ph('ph11'), (1.2, 2.02, 1.5), w=0.16, rot=(R(80), 0, R(8)))
    fb = [(fr('pell_burn'), fr('burn_cu', 1.0))]
    vis_tree(burn, fb)
    burn.scale = (1, 1, 1); burn.keyframe_insert('scale', frame=fr('burn_cu'))
    burn.scale = (0.25, 0.25, 0.25); burn.keyframe_insert('scale', frame=fr('burn_cu', 1.0))
    energy('sfire', [(1, 0), (fr('pell_burn', 0.4), 0), (fr('pell_burn', 0.4) + 2, 90), (fr('burn_cu', 1.0) + 1, 0)])
    for fl_ in S['flames']:
        TW.vis([fl_], fb)
    pell = spawn('pell', 'pell', PELL, R(180)); at(pell, 1, PELL, R(180))
    lily = spawn('lily', 'kid', LPS, 0.0); at(lily, 1, LPS, 0.0)
    face(pell, 1, 'neutral'); face(lily, 1, 'uneasy')
    pose(pell, 1, Head=(-14, 0, 0), Upperarm_L=(48, 0, -8), Upperarm_R=(48, 0, 8))
    pose(lily, 1, Upperarm_L=(0, 0, 6), Upperarm_R=(0, 0, -6))
    # L03 inspecting with the loupe, L05-L07 the rules (he looks up at her), L08 the burn bucket
    pose(pell, fr('pell_loupe', 1.0), Head=(-16, 0, 4), Upperarm_L=(52, 0, -8), Upperarm_R=(52, 0, 8))
    face(pell, fr('pell_warn'), 'uneasy'); pose(pell, fr('pell_warn'), Head=(2, 0, -4), Upperarm_R=(70, 0, -10))
    face(lily, fr('lily_listen'), 'scared'); pose(lily, fr('lily_listen'), Head=(6, 0, 3))
    at(pell, fr('pell_burn'), PB, R(180)); face(pell, fr('pell_burn'), 'neutral')
    AC.grab(pose, pell, fr('pell_burn'), 'R', fwd=78, out=4, base=dict(Head=(-18, 0, 0)))
    pose(pell, fr('burn_cu', 1.0), Head=(-18, 0, 0), Upperarm_R=(78, 0, -4))
    # L10-L13: the prints (hands laying them out)
    at(pell, fr('p8'), PELL, R(180)); pose(pell, fr('p8'), Head=(-20, 0, 0), Upperarm_L=(60, 0, -6), Upperarm_R=(60, 0, 6))
    # L16-L20: the 12th print is empty; Pell is not relieved
    face(lily, fr('card12'), 'smile'); pose(lily, fr('card12'), Head=(-10, 0, 0))
    face(lily, fr('ps_two'), 'smile'); pose(lily, fr('ps_two'), Head=(2, 0, 4), Upperarm_L=(0, 0, 6), Upperarm_R=(0, 0, -6))
    face(pell, fr('ps_two'), 'uneasy'); pose(pell, fr('ps_two'), Head=(-6, 0, 0))
    face(pell, fr('pell_grave'), 'scared'); pose(pell, fr('pell_grave'), Head=(0, 0, -5))
    face(pell, fr('pell_talk'), 'uneasy'); pose(pell, fr('pell_talk'), Head=(4, 0, 4), Upperarm_R=(62, 0, -14))
    react(lily, fr('lily_fear', 0.2), 'confused')
    pose(pell, fr('card87'), Head=(-20, 0, 0), Upperarm_L=(60, 0, -6), Upperarm_R=(60, 0, 6))
    face(pell, fr('pell_dark'), 'terrified'); pose(pell, fr('pell_dark'), Head=(-4, 0, 6))
    react(lily, fr('lily_shock', 0.1), 'shock')
    LILY_IN = {'lily_listen', 'ps_two', 'lily_fear', 'lily_shock', 'rules', 'rules_red'}
    PELL_OUT = {'lily_listen', 'lily_fear', 'lily_shock'}
    for s_ in MINE:
        if s_['tag'] in LILY_IN:
            at(lily, s_['f0'], LPS, 0.0)
        else:
            park_off(lily, s_['f0'])
        if s_['tag'] in PELL_OUT:
            park_off(pell, s_['f0'])
        else:
            at(pell, s_['f0'], PB if s_['tag'] in ('pell_burn', 'burn_cu') else PELL, R(180))


def build_BR():
    B = A.bedroom('b')
    hz.light('AREA', 'bfront', (0.2, 0.2, 2.2), 70, (0.55, 0.65, 1.0), size=3.0, rot=(R(70), 0, 0))
    lily = spawn('lily', 'kid', (LB_SIT[0], LB_SIT[1], 0.66 - 1.5 * 0.254), R(-90))
    sit(lily, 1, 0.66, LB_SIT, R(-90), Upperarm_L=(30, 0, 6), Upperarm_R=(30, 0, -6))
    guest = spawn('guest', 'guest', GBR, rz_to(GBR, LB_SIT)); at(guest, 1, GBR, rz_to(GBR, LB_SIT))
    ge = EN.glow_eyes(guest); long_limbs(guest)
    bo = boo('bboo', (-1.62, 3.45, 0.7), R(-60), 0.2)
    face(lily, 1, 'uneasy'); face(guest, 1, 'grin')
    park_off(guest, 1)
    # L21: awake, something in the house; L22: the photo slides under the door into the hall light
    react(lily, fr('br_awake', 0.45), 'shock', base=dict(Upperleg_L=(90, 0, 0), Upperleg_R=(90, 0, 0)))
    sit(lily, fr('br_awake', 0.45) + 10, 0.66, LB_SIT, R(-90), Head=(6, -20, 0), Upperarm_L=(40, 0, -14), Upperarm_R=(40, 0, 14))
    face(lily, fr('br_awake', 0.45) + 9, 'scared')
    energy('bhall', [(1, 0), (fr('br_awake', 0.2), 0), (fr('br_awake', 0.2) + 3, 60)])
    card = A.print_card('slid', ph('phsleep'), (2.1, 1.0, 0.004), w=0.2, rot=(0, 0, R(6)))
    card.keyframe_insert('location', frame=fr('door_gap', 0.2))
    card.location = (1.52, 1.0, 0.004); card.keyframe_insert('location', frame=fr('door_gap', 0.75))
    vis_tree(card, [(fr('door_gap'), fr('sleep_card', 1.0))])
    # L24: she sits facing the room with her eyes shut; he is in the corner. L25: he is right beside her
    sit(lily, fr('dont_look'), 0.66, LB_SIT, R(-90), Head=(-22, 0, 0), Upperarm_L=(68, 0, -8), Upperarm_R=(68, 0, 8))
    face(lily, fr('dont_look'), 'blink')
    at(guest, fr('dont_look'), GBR, rz_to(GBR, LB_SIT)); EN.eyes_on(ge, fr('dont_look'), True)
    pose(guest, fr('dont_look'), Head=(-8, 0, 0))
    EN.wrong_stand(guest, fr('guest_corner'), fr('guest_corner', 1.0), pose, base=dict(Head=(-8, 0, 0)), tilt_to=30)
    GL = (-0.85, 3.9, 0.0)
    at(guest, fr('no_look'), GL, R(180)); face(guest, fr('no_look'), 'void')
    pose(guest, fr('no_look'), Uppertorso=(-16, 0, 0), Head=(-8, 0, 10), Upperarm_L=(20, 0, 0), Upperarm_R=(48, 0, 10))
    pose(guest, fr('no_look', 1.0), 'LINEAR', Uppertorso=(-20, 0, 0), Head=(-10, 0, 20), Upperarm_L=(20, 0, 0), Upperarm_R=(52, 0, 10))
    tremble(lily, fr('no_look'), fr('no_look', 1.0), dict(Head=(-22, 0, 0), Upperarm_L=(68, 0, -8), Upperarm_R=(68, 0, 8),
                                                          Upperleg_L=(90, 0, 0), Upperleg_R=(90, 0, 0)), amp=1.4)
    face(lily, fr('no_look'), 'blink')
    park_off(guest, fr('no_look', 1.0) + 1)
    # PHOTO: Lily asleep, taken from the corner (the Guest's point of view)
    f = pfr('phsleep')
    lie_key(lily, f, LB_LIE); face(lily, f, 'blink'); pose(lily, f)
    rot_reset(lily, f - 1, R(-90))


def build_KT():
    A.kitchen('k')
    hz.light('POINT', 'kpendant', (-0.4, 1.7, 2.1), 90, (1.0, 0.8, 0.55), size=0.25)
    hz.sphere('kshade', (-0.4, 1.7, 2.25), 0.22, hz.mat_emit('kshm', (1.0, 0.8, 0.55), 3.0), scale=(1, 1, 0.55))
    hz.light('AREA', 'kfront', (-0.4, -1.6, 1.8), 220, (1.0, 0.93, 0.86), size=3.0, rot=(R(80), 0, 0))
    A.print_card('fcard', ph('phfam'), FCARD, w=0.24, rot=(R(90), 0, R(0)), bottom=0.05)
    hz.sphere('fmag', (FCARD[0], 3.27, FCARD[2] + 0.13), 0.018, hz.mat('fmagm', (0.85, 0.1, 0.1), 0.3), scale=(1, 0.5, 1))
    mom = spawn('mom', 'mom', (KMOM[0], KMOM[1], 0.0), KM_RZ)
    sit(mom, 1, 0.475, KMOM, KM_RZ, Upperarm_L=(40, 0, -6), Upperarm_R=(40, 0, 6))
    girl = spawn('copy', 'kid', (KG[0], KG[1], 0.0), R(180))
    sit(girl, 1, 0.475, KG, R(180), Upperarm_L=(50, 0, -14), Upperarm_R=(50, 0, 14))
    bo = boo('kboo', (-0.4, 2.3, 0.75), R(180), 0.2)
    lily = spawn('lily', 'kid', LK, LK_RZ); at(lily, 1, LK, LK_RZ)
    face(mom, 1, 'smile'); face(girl, 1, 'blank'); face(lily, 1, 'uneasy')
    pose(lily, 1, Head=(-2, 0, 0), Upperarm_L=(0, 0, 6), Upperarm_R=(0, 0, -6))
    # L26: Lily walks to the fridge (she is seen at it during the push)
    walk(lily, fr('kt_morning'), fr('kt_morning', 0.85), (0.4, 0.8, 0.0), (1.55, 2.6, 0.0))
    park_off(lily, fr('fridge_push'))
    # L29: Mom talks to the girl at the table; the girl turns her blank face slowly toward Lily
    at(lily, fr('mom_table'), LK, LK_RZ); face(lily, fr('mom_table'), 'confused')
    pose(lily, fr('mom_table'), **REACT_P['confused'])
    sit(mom, fr('mom_table'), 0.475, KMOM, KM_RZ, Head=(4, 0, 6), Upperarm_L=(40, 0, -6), Upperarm_R=(75, 0, 14))
    sit(girl, fr('faceless_cu'), 0.475, KG, R(180), Head=(0, 0, 0), Upperarm_L=(50, 0, -14), Upperarm_R=(50, 0, 14))
    sit(girl, fr('faceless_cu', 1.0), 0.475, KG, R(180), Head=(0, -24, 6), Upperarm_L=(50, 0, -14), Upperarm_R=(50, 0, 14))
    # L30: the scream; Mom turns to her and looks right through her, still smiling
    react(lily, fr('lily_scream', 0.05), 'scream')
    tremble(lily, fr('lily_scream', 0.4), fr('through_me', 1.0), REACT_P['scream'], amp=1.4)
    rz_l = rz_to(KMOM, LK)
    sit(mom, fr('through_me'), 0.475, KMOM, rz_l, Head=(2, 0, 0), Upperarm_L=(40, 0, -6), Upperarm_R=(40, 0, 6))
    sit(girl, fr('through_me'), 0.475, KG, R(180), Head=(0, -40, 8), Upperarm_L=(50, 0, -14), Upperarm_R=(50, 0, 14))
    all_walk_starts(mom, []); WALKF.discard(('mom', fr('through_me')))
    sw = D.objects['ksunwin'].data
    sw.energy = 520; sw.color = (1.0, 0.9, 0.72); sw.keyframe_insert('energy', frame=1); sw.keyframe_insert('color', frame=1)


{'ST': build_ST, 'PS': build_PS, 'BR': build_BR, 'KT': build_KT}[PLACE]()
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
