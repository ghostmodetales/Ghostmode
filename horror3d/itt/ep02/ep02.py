"""EP02 "The Count": the full episode (v6 look, owner brief 2026-12-31). 59 narration lines, one place per process.

Every shot belongs to one place; a run builds ONLY that place (its set, light and cast) and renders only that place's
frames, so the far sets cost nothing. Places: ST street + our porch (lookdev env, look D golden dusk), KT kitchen,
BR Theo's bedroom, PK the park by the swings. Characters: the SoftGB R6 rig (private, never committed) with our own
hair (lib/gamehair.py v6 clumps), clothes and decals (itt/softgb/paint.py).

  SOFTGB_DIR=... python ep02.py -- --place ST --stills auto --pct 50 --spp 8 --out st      # one still per shot
  SOFTGB_DIR=... python ep02.py -- --place ST --out out/frames                              # render that place's frames
  python ep02.py -- --place ST --qc 1                                                       # framing check, no render
"""
import sys, os, math, json, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
sys.path.insert(0, HERE)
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
    hz.new_scene(spp=14, look='AgX - Punchy', exposure={'KT': 0.25, 'BR': 0.6, 'PK': 0.55}[PLACE])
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


END = F(t_('L59', 1.0) + 0.3)


def rz_to(src, dst):
    """rig rotation that faces from src toward dst (rest pose faces +Y)"""
    return math.atan2(-(dst[0] - src[0]), dst[1] - src[1])


# ================================================================ shot list (every place). cut = 0.08 s before the line
# (key, frac, place, p0, t0, p1, t1, lens, roll)
SH = []


def shot(key, frac, place, p0, t0, p1=None, t1=None, lens=32, roll=0.0, tag=''):
    SH.append(dict(key=key, frac=frac, place=place, p0=p0, t0=t0, p1=p1 or p0, t1=t1 or t0, lens=lens, roll=roll, tag=tag))


# ---- ST: the hook (a man moves under a lamp that counts 2 - and is gone), then the rules
shot('L01', 0.0, 'ST', (22.05, -4.7, 0.95), (22.45, -1.1, 1.05), (22.15, -4.0, 0.95), (22.45, -1.1, 1.0), 30, 1.5, 'vanish')
shot('L01', 0.5, 'ST', (-5.55, 1.05, 1.32), (-6.05, -0.9, 1.22), (-5.62, 0.66, 1.30), (-6.08, -0.9, 1.22), 38, 0.0, 'lily_mcu')
shot('L02', 0.0, 'ST', (-6.22, -0.62, 1.56), (-6.4, -1.45, 1.5), (-6.28, -0.86, 1.53), (-6.4, -1.45, 1.5), 42, 2.0, 'count_A')
shot('L03', 0.0, 'ST', (9.0, -3.9, 1.05), (10.05, -0.9, 1.35), (9.15, -3.45, 1.0), (10.1, -0.9, 1.35), 30, -2.0, 'pell_frozen')
shot('L04', 0.0, 'ST', (-7.05, 1.0, 0.42), (-6.2, -0.9, 0.95), (-6.95, 0.8, 0.46), (-6.15, -0.95, 1.05), 22, 3.0, 'two_shadows')
shot('L05', 0.0, 'ST', (2.2, -4.3, 1.45), (4.2, -0.8, 0.95), (8.6, -4.3, 1.45), (10.4, -0.8, 0.95), 28, 0.0, 'pairs')
shot('L06', 0.0, 'ST', (23.7, 1.4, 1.95), (21.7, -2.3, 1.45), (23.35, 0.9, 1.9), (21.8, -2.3, 1.45), 26, -1.5, 'bus')
shot('L07', 0.0, 'ST', (7.9, -3.3, 0.55), (9.55, -1.2, 3.6), (8.15, -3.0, 0.6), (9.55, -1.2, 3.7), 24, 2.0, 'ladder')
shot('L07', 0.52, 'ST', (11.2, -2.6, 2.3), (10.1, -1.2, 3.75), (11.1, -2.45, 2.35), (10.1, -1.2, 3.8), 30, -3.0, 'bell')                  # camera aimed at the bell at build time
shot('L08', 0.0, 'ST', (15.5, -5.5, 7.0), (10.0, -1.0, 0.8), (7.0, -5.0, 6.4), (9.6, -1.0, 0.8), 26, 0.0, 'drone')
shot('L08', 0.52, 'ST', (12.6, -3.7, 1.3), (11.6, -0.7, 1.0), (9.2, -3.7, 1.3), (8.4, -0.7, 1.0), 30, 0.0, 'walk_past')
shot('L09', 0.0, 'ST', (0.45, 1.6, 1.45), (0.0, 5.6, 1.15), (0.35, 2.3, 1.4), (0.0, 5.6, 1.1), 32, 0.0, 'porch3')
# ---- KT: dinner
shot('L10', 0.0, 'KT', (-1.95, 1.05, 1.25), (0.45, 1.7, 0.95), (-1.85, 1.15, 1.23), (0.45, 1.7, 0.95), 50, 2.0, 'theo_mcu')
shot('L11', 0.0, 'KT', (0.95, 0.45, 1.15), (2.05, 3.35, 0.75), (1.05, 0.6, 1.12), (2.05, 3.35, 0.8), 28, 0.0, 'stairs')
shot('L11', 0.55, 'KT', (0.12, 1.45, 1.1), (0.15, 1.65, 0.77), (0.13, 1.5, 1.05), (0.15, 1.65, 0.77), 40, 4.0, 'peas')
shot('L11', 0.78, 'KT', (1.45, 1.05, 1.5), (-0.8, 2.2, 0.95), (1.38, 1.1, 1.48), (-0.8, 2.2, 0.95), 26, -2.0, 'us')
shot('L12', 0.0, 'KT', (-0.4, -0.55, 2.45), (-0.4, 1.7, 0.75), (-0.4, -0.35, 2.42), (-0.4, 1.7, 0.75), 24, 0.0, 'table_high')
shot('L13', 0.0, 'KT', (0.95, 1.0, 1.2), (-1.25, 1.75, 1.05), (0.85, 1.05, 1.19), (-1.25, 1.75, 1.05), 55, -2.0, 'lily_cu')
shot('L14', 0.0, 'KT', (-0.2, 0.15, 1.25), (-0.35, 2.4, 1.1), (-0.25, 0.35, 1.24), (-0.35, 2.4, 1.1), 32, 1.5, 'mom_ms')
# ---- ST: our streetlight, the cocoa, Dad's whistle (memory, day)
shot('L15', 0.0, 'ST', (0.35, 4.45, 0.55), (-6.4, -1.55, 2.4), (0.25, 4.2, 0.6), (-6.4, -1.55, 2.5), 26, 0.0, 'porch_lamp')
shot('L16', 0.0, 'ST', (-6.2, -0.55, 1.45), (-6.4, -1.45, 1.5), (-6.3, -0.85, 1.48), (-6.4, -1.45, 1.5), 40, -3.0, 'count_one')
shot('L17', 0.0, 'ST', (1.85, 2.3, 1.05), (0.3, 4.75, 0.85), (1.7, 2.5, 1.02), (0.3, 4.75, 0.8), 28, 0.0, 'cocoa')
shot('L18', 0.0, 'ST', (1.6, 2.75, 0.92), (0.3, 4.55, 0.55), (1.5, 2.9, 0.9), (0.3, 4.55, 0.5), 32, 0.0, 'cocoa_day')
shot('L19', 0.0, 'ST', (0.25, -0.9, 1.75), (0.0, 6.0, 1.5), (0.2, 1.6, 1.7), (0.0, 6.5, 1.5), 30, 0.0, 'dad_memory')
# ---- BR: Theo's empty bed
shot('L20', 0.0, 'BR', (0.0, 0.3, 1.5), (-0.9, 3.2, 0.6), (-0.3, 1.2, 1.35), (-0.9, 3.2, 0.6), 28, 0.0, 'bed')
shot('L21', 0.0, 'BR', (1.25, 1.45, 0.62), (0.55, 2.3, 0.02), (1.2, 1.52, 0.6), (0.55, 2.3, 0.02), 30, 3.0, 'boots')
shot('L21', 0.55, 'BR', (-0.55, 2.15, 1.4), (-1.68, 3.1, 0.62), (-0.62, 2.25, 1.36), (-1.68, 3.1, 0.62), 32, 0.0, 'pillow')
# ---- PK: the park
shot('L22', 0.0, 'PK', (-12.0, -9.0, 8.0), (-7.0, -1.6, 0.5), (-6.0, -8.0, 7.2), (-2.5, -1.2, 0.5), 26, 0.0, 'drone_run')
shot('L23', 0.0, 'PK', (1.45, -2.7, 1.15), (0.25, -0.1, 0.75), (1.3, -2.45, 1.12), (0.25, -0.1, 0.75), 30, -2.0, 'theo_frozen')
shot('L24', 0.0, 'PK', (-1.05, -0.95, 1.55), (-1.15, -0.25, 1.5), (-1.08, -0.8, 1.53), (-1.15, -0.25, 1.5), 40, 2.0, 'pk_two')
shot('L25', 0.0, 'PK', (-4.2, -3.2, 0.8), (-2.6, -1.2, 0.9), (-1.6, -3.2, 0.9), (-0.4, -0.3, 0.9), 26, 0.0, 'run_in')
shot('L25', 0.66, 'PK', (-1.0, -0.85, 1.6), (-1.15, -0.25, 1.5), (-1.05, -0.75, 1.58), (-1.15, -0.25, 1.5), 45, -3.0, 'pk_three')
shot('L26', 0.0, 'PK', (-0.95, -2.45, 1.05), (-0.35, -0.25, 1.0), (-0.9, -2.3, 1.04), (-0.35, -0.25, 1.0), 45, 2.5, 'lily_freeze')
shot('L27', 0.0, 'PK', (0.05, -2.55, 1.0), (-0.05, -0.2, 0.9), (0.0, -2.35, 0.98), (-0.05, -0.2, 0.9), 32, 0.0, 'whisper')
shot('L28', 0.0, 'PK', (3.2, -6.0, 6.5), (0.0, 0.0, 0.4), (3.0, -5.6, 6.3), (0.0, 0.0, 0.4), 26, 0.0, 'pk_high')
shot('L29', 0.0, 'PK', (-1.12, -0.7, 1.5), (-1.15, -0.25, 1.5), (-1.13, -0.62, 1.5), (-1.15, -0.25, 1.5), 50, 0.0, 'pk_four')
shot('L30', 0.0, 'PK', (-0.95, 0.45, 1.22), (-0.35, -0.25, 1.12), (-0.88, 0.32, 1.2), (-0.35, -0.25, 1.12), 50, 3.0, 'ear')
shot('L31', 0.0, 'PK', (-1.34, 1.0, 1.56), (-1.15, 0.12, 1.5), (-1.3, 0.9, 1.55), (-1.15, 0.12, 1.5), 40, -2.0, 'pk_five')
shot('L32', 0.0, 'PK', (-4.2, -4.6, 2.6), (0.0, 0.0, 0.5), (-3.8, -4.2, 2.5), (0.0, 0.0, 0.5), 24, 0.0, 'pool_shrinks')
shot('L33', 0.0, 'PK', (-1.6, -1.9, 1.55), (13.0, 9.0, 1.2), (-1.5, -1.8, 1.55), (13.0, 9.0, 1.2), 50, 0.0, 'pell_far')
shot('L34', 0.0, 'PK', (-1.05, -0.9, 1.5), (-1.15, -0.25, 1.5), (-1.07, -0.82, 1.5), (-1.15, -0.25, 1.5), 42, 3.0, 'pk_six')
shot('L34', 0.5, 'PK', (-1.34, 1.0, 1.56), (-1.15, 0.12, 1.5), (-1.3, 0.9, 1.55), (-1.15, 0.12, 1.5), 40, -3.0, 'pk_seven')
shot('L35', 0.0, 'PK', (0.95, -1.95, 0.88), (0.25, -0.1, 0.85), (0.9, -1.85, 0.87), (0.25, -0.1, 0.85), 55, -1.5, 'theo_cu')
shot('L36', 0.0, 'PK', (-1.03, -0.85, 1.52), (-1.15, -0.25, 1.5), (-1.06, -0.72, 1.51), (-1.15, -0.25, 1.5), 45, 1.5, 'pk_eight')
shot('L37', 0.0, 'PK', (-1.25, -1.95, 1.05), (-0.35, -0.25, 1.0), (-1.2, -1.85, 1.04), (-0.35, -0.25, 1.0), 50, -2.0, 'lily_cu_pk')
shot('L38', 0.0, 'PK', (0.85, -1.65, 0.42), (0.25, -0.1, 0.85), (0.8, -1.55, 0.44), (0.25, -0.1, 0.85), 30, 2.0, 'theo_low')
shot('L39', 0.0, 'PK', (0.0, -7.2, 1.6), (0.0, 0.0, 0.9), (0.0, -6.2, 1.5), (0.0, 0.0, 0.9), 30, 0.0, 'dark_edge')
# ---- flashbacks (ST, KT)
shot('L40', 0.0, 'ST', (-6.3, -2.65, 1.5), (-6.4, -1.7, 1.5), (-6.33, -2.35, 1.5), (-6.4, -1.7, 1.5), 40, 2.0, 'flash_one')
shot('L41', 0.0, 'ST', (1.3, 3.2, 0.8), (0.35, 4.72, 0.4), (1.22, 3.35, 0.78), (0.35, 4.72, 0.4), 40, -2.0, 'flash_mug')
shot('L42', 0.0, 'KT', (-0.4, -0.55, 2.45), (-0.4, 1.4, 0.75), (-0.4, -0.4, 2.43), (-0.4, 1.4, 0.75), 24, 2.0, 'flash_chair')
# ---- PK: Dad
shot('L43', 0.0, 'PK', (1.6, 4.6, 0.7), (0.3, 0.0, 1.3), (1.5, 4.2, 0.72), (0.3, 0.0, 1.3), 26, 0.0, 'dad_enters')
shot('L44', 0.0, 'PK', (-1.34, 1.0, 1.56), (-1.15, 0.12, 1.5), (-1.3, 0.9, 1.55), (-1.15, 0.12, 1.5), 40, 2.0, 'pk_still8')
shot('L45', 0.0, 'PK', (-1.0, -2.4, 1.05), (-0.35, -0.25, 1.0), (-0.95, -2.25, 1.04), (-0.35, -0.25, 1.0), 45, 0.0, 'lily_real')
shot('L46', 0.0, 'PK', (1.6, 2.7, 2.3), (0.2, -6.0, 1.3), (1.55, 2.55, 2.28), (0.2, -6.0, 1.3), 30, 0.0, 'dad_ots')
shot('L47', 0.0, 'PK', (1.3, -1.7, 0.95), (0.3, -0.05, 1.0), (1.25, -1.6, 0.95), (0.3, -0.05, 1.0), 32, -1.5, 'dad_hand')
shot('L48', 0.0, 'PK', (-3.6, -1.4, 2.1), (0.5, -4.0, 1.0), (-3.4, -1.6, 2.05), (0.5, -5.0, 1.0), 24, 0.0, 'dad_leaves')
shot('L49', 0.0, 'PK', (-1.05, -0.9, 1.5), (-1.15, -0.25, 1.5), (-1.06, -0.85, 1.5), (-1.15, -0.25, 1.5), 45, 0.0, 'pk_7')
shot('L49', 0.33, 'PK', (-1.34, 1.0, 1.56), (-1.15, 0.12, 1.5), (-1.3, 0.9, 1.55), (-1.15, 0.12, 1.5), 40, -3.0, 'pk_5')
shot('L49', 0.66, 'PK', (-1.08, -0.78, 1.48), (-1.15, -0.25, 1.5), (-1.1, -0.7, 1.48), (-1.15, -0.25, 1.5), 50, 3.0, 'pk_2')
# ---- ST: home
shot('L50', 0.0, 'ST', (5.6, -0.05, 1.0), (9.0, -0.75, 0.95), (1.3, -0.05, 1.0), (3.8, -0.75, 0.95), 30, 0.0, 'run_home')
shot('L51', 0.0, 'ST', (0.5, 2.3, 1.45), (0.0, 5.3, 1.05), (0.45, 2.6, 1.42), (0.0, 5.3, 1.05), 32, -1.5, 'mom_grabs')
shot('L52', 0.0, 'ST', (-6.0, 0.25, 1.6), (-6.4, -1.45, 1.5), (-6.2, -0.6, 1.55), (-6.4, -1.45, 1.5), 40, 0.0, 'count_zero')
shot('L53', 0.0, 'ST', (1.6, 2.75, 0.92), (0.3, 4.55, 0.55), (1.5, 2.9, 0.9), (0.3, 4.55, 0.5), 32, 0.0, 'cocoa_full')
# ---- KT: breakfast
shot('L54', 0.0, 'KT', (1.7, -1.0, 1.65), (-0.4, 1.9, 0.9), (1.55, -0.8, 1.62), (-0.4, 1.9, 0.9), 24, 0.0, 'breakfast')
shot('L55', 0.0, 'KT', (-0.4, -0.55, 2.45), (-0.4, 1.7, 0.75), (-0.4, -0.38, 2.42), (-0.4, 1.7, 0.75), 24, -1.5, 'count4_again')
shot('L56', 0.0, 'KT', (0.05, 0.55, 1.35), (-0.4, 2.5, 1.25), (0.0, 0.7, 1.34), (-0.4, 2.5, 1.25), 60, 1.5, 'mom_chair')
shot('L57', 0.0, 'KT', (-0.72, 2.25, 1.2), (0.45, 1.75, 1.0), (-0.66, 2.2, 1.19), (0.45, 1.75, 1.0), 30, -2.0, 'not_chair')
shot('L58', 0.0, 'KT', (0.6, 1.15, 1.3), (-1.6, 1.75, 1.2), (-0.15, 1.42, 1.28), (-1.6, 1.75, 1.2), 30, 0.0, 'behind_me')
# ---- ST: the loop back to frame 1
shot('L59', 0.0, 'ST', (-5.55, 1.05, 1.32), (-6.05, -0.9, 1.22), (-5.6, 0.72, 1.31), (-6.08, -0.9, 1.22), 38, 0.0, 'end_loop')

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
def build_ST():
    TW.street_extras(night=True)
    TW.car('car1', (1.8, -6.4, 0.0), (0.75, 0.1, 0.08))
    c2 = TW.car('car2', (-30.0, -5.6, 0.0), (0.12, 0.34, 0.75))
    for f, x in ((1, -30.0), (fr('two_shadows'), -26.0), (fr('two_shadows', 1.0), 6.0), (fr('pairs', 1.0), 40.0)):
        c2.root.location = (x, -5.6, 0); c2.root.keyframe_insert('location', frame=f)
    bs, dL, dR = TW.bus('bus', (18.0, -3.55, 0.0))
    for ob in [bs.root]:
        TW.vis([o_ for o_ in bs.coll.all_objects if o_.type in ('MESH', 'LIGHT')], [(fr('bus'), fr('bus', 1.0))])
    for d_, sgn in ((dL, -1), (dR, 1)):
        x0 = d_.location.x
        for f, dx in ((fr('bus', 0.6), 0.0), (fr('bus', 0.6) + 8, sgn * 0.55)):
            d_.location.x = x0 + dx; d_.keyframe_insert('location', index=0, frame=f)
    # counters on our three lamps (A: ours; B: Mr. Pell's; C: the bus stop / the hook); +Y faces the houses, -Y the street
    TW.display('dA', (-6.4, -1.55), z=1.5); TW.display('dA2', (-6.4, -1.55), z=1.5, face=-1)
    TW.display('dB', (9.5, -1.55), z=1.5); TW.display('dB2', (9.5, -1.55), z=1.5, face=-1)
    TW.display('dC', (22.0, -1.55), z=1.5); TW.display('dC2', (22.0, -1.55), z=1.5, face=-1)
    fh = fr('vanish', 0.0)
    van = fh + 27                                           # the frame he is taken
    ours = [(1, 2), (fr('count_one') - 30, 1), (fr('flash_one'), 1), (fr('run_home'), 1), (fr('count_zero', 0.45), 0), (fr('end_loop'), 2)]
    TW.digits('dA', ours); TW.digits('dA2', ours)
    pells = [(1, 2), (fr('ladder'), 1), (fr('drone'), 2)]
    TW.digits('dB', pells); TW.digits('dB2', pells)
    stop = [(1, 2), (van - 4, None), (van - 2, 8), (van, None), (van + 3, 0), (fr('bus'), 3), (fr('bus', 0.55), 2)]
    TW.digits('dC', stop); TW.digits('dC2', stop)
    energy('sl3sl', [(1, 520), (van - 5, 60), (van - 3, 700), (van - 1, 0), (van + 2, 0), (van + 5, 520)])
    constant_all(D.objects['sl3sl'].data)
    # the shadow-only presence next to Lily (L01, L04, L59) and the extra one at the bus stop (L06)
    u1 = TW.unseen('uA', (-6.45, -0.95, 0.14))
    TW.vis(u1, [(1, fr('count_A', 1.0)), (fr('two_shadows'), fr('two_shadows', 1.0)), (fr('end_loop'), END)])
    hz.light('SPOT', 'slA_boost', (-5.25, -1.55, 4.9), 1500, (1, 0.66, 0.36), spot=80, blend=0.25, shadow_soft=0.03)
    uB = TW.unseen('uB', (21.4, -1.7, 0.14))
    TW.vis(uB, [(fr('bus'), fr('bus', 0.55))])
    # ---------------- cast
    lily = spawn('lily', 'kid', (-5.85, -0.8, 0.14), R(-8))
    mom = spawn('mom', 'mom', (6.0, -0.15, 0.14), R(90))
    pell = spawn('pell', 'pell', (10.5, -0.75, 0.14), R(192))
    theo = spawn('theo', 'theo', (2.0, 5.4, 0.5), R(-90))
    dad = spawn('dad', 'dad', (0.0, 1.0, 0.14), 0.0)
    rman = spawn('rman', 'rman', (22.45, -1.0, 0.14), R(176))
    rwom = spawn('rwoman', 'rwoman', (4.0, -0.95, 0.14), R(-90))
    rboy = spawn('rboy', 'rboy', (4.0, -0.45, 0.14), R(-90))
    rgirl = spawn('rgirl', 'rgirl', (9.95, -1.0, 0.14), R(180))
    rgran = spawn('rgran', 'rgran', (12.0, 5.6, 0.5), R(160))
    at(theo, 1, (45, 45, -60), 0.0); at(mom, 1, (30, 52, -60), 0.0)
    # ---- the hook: a man with groceries under the lamp that says 2. He steps out of the light; it takes him.
    bag, apples = TW.grocery_bag('bag', (0, 0, 0))
    pose(rman, 1, Head=(4, 0, 0), Upperarm_R=(8, 0, 0))
    face(rman, 1, 'uneasy'); face(rman, fh + 8, 'scared')
    pose(rman, fh + 8, Head=(10, 30, 0), Upperarm_R=(8, 0, 0))                  # glances up at the counter
    walk(rman, fh + 14, van, (22.45, -1.0, 0.14), (22.45, -1.75, 0.14))
    hide_char(rman, [(1, van - 1)])
    p_hand = lambda y: Vector((22.45 - 0.42, y - 0.02, 0.62))
    for f, y in ((1, -1.0), (fh + 14, -1.0), (van - 1, -1.72)):
        bag.location = p_hand(y); bag.keyframe_insert('location', frame=f)
    bag.rotation_euler = (0, 0, 0); bag.keyframe_insert('rotation_euler', frame=van)
    bag.location = Vector((22.4, -1.86, 0.3)); bag.keyframe_insert('location', frame=van + 6)
    bag.rotation_euler = (R(78), R(8), R(20)); bag.keyframe_insert('rotation_euler', frame=van + 6)
    for i, ap in enumerate(apples):                                              # apples roll out toward the curb
        ap.keyframe_insert('location', frame=van + 5)
        ap.location = ap.location + Vector((0.05 * (i - 1), -0.25 - 0.18 * i, -0.14)); ap.keyframe_insert('location', frame=van + 30)
    TW.vis([bag] + apples + [D.objects['bagbread']], [(1, fr('bus', 1.0))])
    # ---- Lily under our lamp (L01b): she saw it. Frozen, terrified, eyes on the far lamp
    at(lily, 1, (-5.85, -0.8, 0.14), R(-8))
    face(lily, 1, 'terrified')
    tremble(lily, fr('lily_mcu'), fr('count_A', 1.0), dict(Head=(2, 34, 0), Upperarm_L=(14, 0, 2), Upperarm_R=(14, 0, -2)), 0.9)
    # L04: low angle, two shadows, the head slides toward the empty space at her left
    pose(lily, fr('two_shadows'), Head=(0, -6, 0), Upperarm_L=(16, 0, 2), Upperarm_R=(16, 0, -2))
    pose(lily, fr('two_shadows', 0.55), Head=(-4, -36, 3), Uppertorso=(0, -6, 0), Upperarm_L=(16, 0, 2), Upperarm_R=(16, 0, -2))
    pose(lily, fr('two_shadows', 0.9), Head=(2, -4, 0), Upperarm_L=(18, 0, 2), Upperarm_R=(18, 0, -2))
    # ---- Mr. Pell frozen under his lamp (L03)
    at(pell, 1, (10.5, -0.75, 0.14), R(192))
    face(pell, 1, 'scared'); face(pell, fr('pell_frozen', 0.6), 'terrified')
    tremble(pell, fr('pell_frozen'), fr('pell_frozen', 1.0), dict(Head=(2, -20, 0), Upperarm_L=(8, 0, 4), Upperarm_R=(8, 0, -4)), 1.4)
    walk(mom, fr('pell_frozen') - 10, fr('pell_frozen', 1.0), (8.6, 0.75, 0.14), (4.4, 0.75, 0.14))
    G.key(mom, fr('pell_frozen'), Head=(0, -30, 0)); face(mom, fr('pell_frozen'), 'uneasy')
    # ---- background life: Mrs. Ross sweeps her porch the whole time (two-beat broom stroke)
    broom = hz.cyl('broom', (0, 0, 0), 0.018, 1.25, hz.mat('broomw', (0.6, 0.42, 0.22), 0.7), 8)
    head_ = hz.cube('broomh', (0, 0, -0.62), (0.26, 0.06, 0.12), hz.mat('broomb', (0.85, 0.7, 0.3), 0.9)); head_.parent = broom
    broom.location = TW.hand_world(rgran, 'R') + Vector((0, -0.1, -0.15)); broom.rotation_euler = (R(-25), 0, 0)
    TW.attach(broom, rgran, 'Upperarm.R', broom.location.copy())
    face(rgran, 1, 'neutral')
    for i, f in enumerate(range(1, fr('porch3'), 14)):
        s_ = 1 if i % 2 else -1
        pose(rgran, f, Head=(12, 0, 0), Uppertorso=(6, s_ * 12, 0), Upperarm_R=(34 + 14 * s_, 0, 0), Upperarm_L=(30 + 14 * s_, 0, 0))
    # ---- L05 pairs walk home counting; L06 they wait for the bus (doors stay shut on 3)
    walk(rwom, fr('pairs') - 5, fr('pairs', 1.0), (3.0, -0.6, 0.14), (12.5, -0.6, 0.14))
    walk(rboy, fr('pairs') - 5, fr('pairs', 1.0), (2.5, -1.35, 0.14), (12.0, -1.35, 0.14))
    face(rwom, 1, 'uneasy'); face(rboy, 1, 'uneasy')
    for a, x in ((rwom, 21.55), (rboy, 22.35)):
        at(a, fr('bus'), (x, -1.7, 0.14), R(180))
        pose(a, fr('bus'), Head=(-6, 0, 0)); pose(a, fr('bus', 0.55), Head=(8, 0, 0)); pose(a, fr('bus', 0.85), Head=(0, 0, 0), Upperleg_L=(18, 0, 0))
    face(rwom, fr('bus'), 'scared'); face(rboy, fr('bus'), 'scared'); face(rwom, fr('bus', 0.62), 'uneasy')
    # ---- L07 Mr. Pell on the ladder at his lamp, a bell on his wrist
    lad = TW.ladder('lad', (9.95, -1.1, 0.14), h=4.4)
    TW.vis([o_ for o_ in lad.coll.all_objects if o_.type == 'MESH'], [(fr('ladder'), fr('bell', 1.0))])
    bel = TW.bell('bell')
    TW.attach(bel, pell, 'Upperarm.R', TW.hand_world(pell, 'R') + Vector((0, 0, 0.12)))
    TW.vis([bel, D.objects['bellband']], [(fr('ladder'), fr('drone'))])
    at(pell, fr('ladder'), (10.05, -1.2, 2.55), R(180)); face(pell, fr('ladder'), 'uneasy')
    pose(pell, fr('ladder'), Head=(18, 0, 0), Upperarm_R=(165, 0, 0), Upperarm_L=(20, 0, 0), Upperleg_L=(26, 0, 0))
    for k in range(6):                                       # little wrist shakes = the bell jingles
        pose(pell, fr('ladder') + 9 * k + 4, Head=(18, 0, 0), Upperarm_R=(165 + (6 if k % 2 else -6), 0, (4 if k % 2 else -4)), Upperarm_L=(20, 0, 0), Upperleg_L=(26, 0, 0))
    for k in range(8):
        pose(pell, fr('bell') + 4 * k, Head=(18, 0, 0), Upperarm_R=(165 + (8 if k % 2 else -8), 0, (6 if k % 2 else -6)), Upperarm_L=(20, 0, 0), Upperleg_L=(26, 0, 0))
    at(pell, fr('drone'), (13.5, 30.0, -60), 0.0)                   # off set after L07
    # ---- L08 a neighbour frozen under a light; Lily and Mom walk past without looking
    at(rgirl, 1, (30, 30, -60), 0.0)
    at(rgirl, fr('drone'), (9.95, -1.0, 0.14), R(180)); face(rgirl, fr('drone'), 'terrified')
    tremble(rgirl, fr('drone'), fr('walk_past', 1.0), dict(Head=(4, 0, 0), Upperarm_L=(6, 0, 3), Upperarm_R=(6, 0, -3)), 1.6)
    at(rgirl, fr('walk_past', 1.0) + 1, (30, 30, -60), 0.0)
    at(rwom, fr('drone'), (30, 40, -60), 0.0); at(rboy, fr('drone'), (31, 40, -60), 0.0)
    walk(lily, fr('walk_past') - 6, fr('walk_past', 1.0), (13.4, -0.3, 0.14), (7.6, -0.3, 0.14))
    walk(mom, fr('walk_past') - 6, fr('walk_past', 1.0), (13.2, 0.2, 0.14), (7.4, 0.2, 0.14))
    face(lily, fr('walk_past'), 'uneasy'); face(mom, fr('walk_past'), 'neutral')
    # ---- L09 the porch: me, Mom, then Theo
    at(lily, fr('porch3'), (0.55, 5.55, 0.5), R(180)); at(mom, fr('porch3'), (-0.65, 5.85, 0.5), R(185))
    pose(lily, fr('porch3'), Head=(0, 8, 0)); pose(mom, fr('porch3'), Head=(4, 0, 0), Upperarm_R=(12, 0, 0))
    face(lily, fr('porch3'), 'neutral'); face(mom, fr('porch3'), 'smile'); face(lily, fr('porch3', 0.8), 'smile')
    walk(theo, fr('porch3', 0.6), fr('porch3', 1.0), (2.3, 5.25, 0.5), (0.05, 5.15, 0.5))
    face(theo, 1, 'smile')
    # ---- L15-L18 our streetlight; the cocoa on the step; morning: empty
    cup, cocoa, steam = TW.mug('mug', (0.38, 4.72, 0.31))
    TW.vis([cup, D.objects['mugh']], [(fr('cocoa', 0.55), fr('cocoa_day', 1.0)), (fr('flash_mug'), fr('flash_mug', 1.0)), (fr('cocoa_full'), fr('cocoa_full', 1.0))])
    TW.vis(cocoa, [(fr('cocoa', 0.55), fr('cocoa', 1.0)), (fr('flash_mug'), fr('flash_mug', 1.0)), (fr('cocoa_full'), fr('cocoa_full', 1.0))])
    TW.vis(steam, [(fr('cocoa', 0.55), fr('cocoa', 1.0)), (fr('flash_mug'), fr('flash_mug', 1.0))])
    for i, st in enumerate(steam):
        for f, dz in ((fr('cocoa', 0.55), 0.0), (fr('cocoa', 1.0), 0.08)):
            st.location.z = 0.31 + 0.18 + 0.05 * i + dz; st.keyframe_insert('location', index=2, frame=f)
    at(mom, fr('cocoa'), (0.3, 4.95, 0.5), R(180)); face(mom, fr('cocoa'), 'neutral')
    pose(mom, fr('cocoa'), Head=(10, 0, 0), Uppertorso=(8, 0, 0), Upperarm_R=(30, 0, 0))
    pose(mom, fr('cocoa', 0.45), Head=(26, 0, 0), Uppertorso=(28, 0, 0), Upperarm_R=(72, 0, 0))
    pose(mom, fr('cocoa', 0.9), Head=(14, 0, 0), Uppertorso=(6, 0, 0), Upperarm_R=(18, 0, 0))
    face(mom, fr('cocoa', 0.6), 'uneasy')
    at(mom, fr('cocoa_day'), (30, 50, -60), 0.0)
    # ---- L19 memory: Dad walks up the path whistling (seen from behind, daylight)
    at(dad, 1, (40, 40, -60), 0.0)
    walk(dad, fr('dad_memory'), fr('dad_memory', 1.0), (0.0, 0.2, 0.14), (0.0, 3.6, 0.14))
    pose(dad, fr('dad_memory'), Head=(-8, 0, 0))
    at(dad, fr('dad_memory', 1.0) + 1, (40, 40, -60), 0.0)
    face(dad, 1, 'smile')
    # ---- L40/L41 flashbacks need nobody; L50 the run home; L51 Mom grabs us
    at(theo, fr('porch3', 1.0) + 1, (45, 45, -60), 0.0)
    walk(lily, fr('run_home') - 4, fr('run_home', 1.0), (9.5, -0.45, 0.14), (2.8, -0.45, 0.14), run=True)
    walk(theo, fr('run_home') - 4, fr('run_home', 1.0), (10.3, -0.85, 0.14), (3.6, -0.85, 0.14), run=True)
    face(lily, fr('run_home'), 'terrified'); face(theo, fr('run_home'), 'scared')
    at(mom, fr('mom_grabs'), (0.0, 5.55, 0.5), R(180)); face(mom, fr('mom_grabs'), 'scared')
    at(lily, fr('mom_grabs'), (-0.36, 5.05, 0.5), R(8)); at(theo, fr('mom_grabs'), (0.36, 5.05, 0.5), R(-8))
    pose(mom, fr('mom_grabs'), Head=(14, 0, 0), Uppertorso=(10, 0, 0), Upperarm_L=(70, 0, -14), Upperarm_R=(70, 0, 14))
    pose(lily, fr('mom_grabs'), Head=(-6, 0, 0), Upperarm_L=(60, 0, 0), Upperarm_R=(60, 0, 0))
    pose(theo, fr('mom_grabs'), Head=(-8, 0, 0), Upperarm_L=(70, 0, 0), Upperarm_R=(70, 0, 0))
    face(lily, fr('mom_grabs'), 'scared'); face(theo, fr('mom_grabs'), 'scared')
    face(mom, fr('mom_grabs', 0.6), 'uneasy')
    # ---- L59: back to frame 1's partner shot - Lily under our lamp, the counter says 2 again
    at(mom, fr('count_zero'), (30, 52, -60), 0.0); at(theo, fr('count_zero'), (46, 46, -60), 0.0)
    at(lily, fr('end_loop'), (-5.85, -0.8, 0.14), R(-8)); face(lily, fr('end_loop'), 'terrified')
    tremble(lily, fr('end_loop'), END, dict(Head=(2, -34, 0), Upperarm_L=(14, 0, 2), Upperarm_R=(14, 0, -2)), 0.9)
    # off-set holds so nobody stands in another shot
    at(lily, fr('pell_frozen'), (40, 60, -60), 0.0); at(lily, fr('two_shadows'), (-5.85, -0.8, 0.14), R(-8))
    at(lily, fr('pairs'), (40, 60, -60), 0.0)
    at(mom, fr('two_shadows'), (40, 62, -60), 0.0)
    at(mom, fr('mom_grabs', 1.0) + 1, (40, 62, -60), 0.0)
    at(pell, fr('two_shadows'), (40, 64, -60), 0.0); at(pell, fr('ladder'), (10.05, -1.2, 2.55), R(180))
    at(lily, fr('porch_lamp'), (40, 60, -60), 0.0); at(lily, fr('run_home'), (9.5, -0.45, 0.14), R(90))
    # daylight for the morning (L18) and the memory (L19): sun up and white, sky blue, lamps off
    day0, day1 = fr('cocoa_day'), fr('dad_memory', 1.0) + 1
    sun = D.objects['sun']
    for f, e, c, rx in ((1, 3.2, (1.0, 0.72, 0.45), 68), (day0, 4.6, (1.0, 0.97, 0.9), 40), (day1, 3.2, (1.0, 0.72, 0.45), 68)):
        sun.data.energy = e; sun.data.color = c; sun.rotation_euler[0] = R(rx)
        sun.data.keyframe_insert('energy', frame=f); sun.data.keyframe_insert('color', frame=f); sun.keyframe_insert('rotation_euler', index=0, frame=f)
    for ln in ('slsl', 'sl2sl', 'sl3sl', 'slA_boost'):
        if ln in D.objects:
            ld = D.objects[ln].data
            e0 = ld.energy if ln != 'sl3sl' else 520
            if ln != 'sl3sl':
                ld.keyframe_insert('energy', frame=1)
            ld.energy = 0; ld.keyframe_insert('energy', frame=day0)
            ld.energy = e0; ld.keyframe_insert('energy', frame=day1)
    w = sc.world.node_tree
    rmp = [n for n in w.nodes if n.type == 'VALTORGB'][0]
    for f, hor, top in ((1, (1.0, 0.56, 0.42), (0.16, 0.2, 0.62)), (day0, (0.55, 0.75, 1.0), (0.1, 0.32, 0.9)), (day1, (1.0, 0.56, 0.42), (0.16, 0.2, 0.62))):
        rmp.color_ramp.elements[0].color = hor + (1,); rmp.color_ramp.elements[1].color = top + (1,)
        rmp.color_ramp.elements[0].keyframe_insert('color', frame=f); rmp.color_ramp.elements[1].keyframe_insert('color', frame=f)
    for idb in (sun, sun.data, w) + tuple(D.objects[n].data for n in ('slsl', 'sl2sl', 'slA_boost') if n in D.objects):
        constant_all(idb)


def build_KT():
    A.kitchen('k')
    wood = D.materials['ktw']
    x, y = -0.4, 0.85                                              # Dad's chair (the 4th place)
    hz.cube('kchair3', (x, y, 0.45), (0.42, 0.42, 0.05), wood, bevel=0.01)
    for dx in (-0.17, 0.17):
        for dy in (-0.17, 0.17):
            hz.cube('kcl3%g%g' % (dx, dy), (x + dx, y + dy, 0.22), (0.04, 0.04, 0.45), wood)
    hz.cube('kchair3b', (x, y - 0.2, 0.75), (0.42, 0.04, 0.55), wood)
    TW.stairs('stair', (2.0, 3.3, 0.0), n=7, rz=R(0))
    TW.peas_plate('peas', (0.15, 1.65, 0.775))
    for i, (px, py) in enumerate(((-0.85, 1.7), (-0.4, 2.15))):
        hz.cyl('plate%d' % i, (px, py, 0.775), 0.13, 0.015, hz.mat('platem', (0.95, 0.95, 0.93), 0.3), 32)
    hz.cyl('kplace3', (-0.4, 1.25, 0.775), 0.13, 0.015, D.materials['platem'], 32)
    pend = hz.light('POINT', 'kpendant', (-0.4, 1.7, 2.1), 70, (1.0, 0.78, 0.5), size=0.25)
    hz.sphere('kshade', (-0.4, 1.7, 2.25), 0.22, hz.mat_emit('kshm', (1.0, 0.8, 0.55), 3.0), scale=(1, 1, 0.55))
    fill = hz.light('AREA', 'kfront', (-0.4, -1.6, 1.8), 140, (1.0, 0.92, 0.85), size=3.0, rot=(R(80), 0, 0))
    lily = spawn('lily', 'kid', (-1.25, 1.7, 0.1), R(-90))
    theo = spawn('theo', 'theo', (0.45, 1.7, 0.1), R(90))
    mom = spawn('mom', 'mom', (-0.4, 2.55, 0.1), R(180))
    SEAT = 0.475
    for f in (1,):
        sit(lily, f, SEAT, (-1.25, 1.7), R(-90))
        sit(theo, f, SEAT, (0.45, 1.7), R(90))
        sit(mom, f, SEAT, (-0.4, 2.55), R(180))
    for a in (lily, theo, mom):
        face(a, 1, 'smile')
    # L10 Theo counts on his fingers (little bobs of the raised hand)
    for k in range(7):
        sit(theo, fr('theo_mcu') + 6 * k, SEAT, (0.45, 1.7), R(90), Head=(6, 0, 0), Upperarm_R=(70 + (8 if k % 2 else 0), 0, 0))
    # L11: stairs - peas - us (he points at each)
    sit(theo, fr('stairs'), SEAT, (0.45, 1.7), R(90), Head=(-10, -60, 0), Upperarm_L=(110, 0, 0))
    sit(theo, fr('peas'), SEAT, (0.45, 1.7), R(90), Head=(24, 10, 0), Upperarm_R=(52, 0, 0))
    sit(theo, fr('us'), SEAT, (0.45, 1.7), R(90), Head=(0, 0, 0), Upperarm_R=(90, 0, 0))
    # L12 "One, two, three, four": Lily, Mom, himself, the empty chair
    tgt = [(-1.25, 1.7), (-0.4, 2.55), None, (-0.4, 0.85)]
    for k, frac in enumerate((0.12, 0.32, 0.52, 0.72)):
        f = fr('table_high', frac)
        if tgt[k] is None:
            sit(theo, f, SEAT, (0.45, 1.7), R(90), Head=(10, 0, 0), Upperarm_R=(40, 0, 30))
        else:
            ang = math.degrees(math.atan2(tgt[k][1] - 1.7, -(tgt[k][0] - 0.45)))     # + = toward his right (+Y)
            sit(theo, f, SEAT, (0.45, 1.7), R(90), Head=(0, ang * 0.6, 0), Upperarm_R=(88, 0, 0), Uppertorso=(0, ang * 0.4, 0))
    face(theo, fr('table_high'), 'smile')
    # L13 Lily's face: "There are three of us"
    face(lily, fr('lily_cu'), 'uneasy')
    sit(lily, fr('lily_cu'), SEAT, (-1.25, 1.7), R(-90), Head=(10, 18, 0))
    # L14 Mom laughs, fixes his hand... then stops smiling
    face(mom, fr('mom_ms'), 'smile'); face(mom, fr('mom_ms', 0.62), 'uneasy')
    sit(mom, fr('mom_ms'), SEAT, (-0.4, 2.55), R(180), Head=(6, 30, 0), Upperarm_L=(60, 0, 0))
    sit(mom, fr('mom_ms', 0.35), SEAT, (-0.4, 2.55), R(180), Head=(8, 34, 0), Upperarm_L=(78, 0, 0))
    sit(mom, fr('mom_ms', 0.62), SEAT, (-0.4, 2.55), R(180), Head=(14, -26, 0), Upperarm_L=(20, 0, 0))
    sit(theo, fr('mom_ms', 0.4), SEAT, (0.45, 1.7), R(90), Head=(0, -20, 0), Upperarm_R=(50, 0, 0))
    # L42 flashback: Theo pointing at the empty chair
    ang = math.degrees(math.atan2(0.85 - 1.7, -(-0.4 - 0.45)))
    sit(theo, fr('flash_chair'), SEAT, (0.45, 1.7), R(90), Head=(0, ang * 0.6, 0), Upperarm_R=(88, 0, 0), Uppertorso=(0, ang * 0.4, 0))
    face(theo, fr('flash_chair'), 'neutral'); face(mom, fr('flash_chair'), 'uneasy'); face(lily, fr('flash_chair'), 'uneasy')
    # breakfast: daylight
    for a, xy, rz in ((lily, (-1.25, 1.7), R(-90)), (mom, (-0.4, 2.55), R(180))):
        sit(a, fr('breakfast'), SEAT, xy, rz)
    face(lily, fr('breakfast'), 'neutral'); face(mom, fr('breakfast'), 'neutral'); face(theo, fr('breakfast'), 'smile')
    sit(theo, fr('breakfast'), SEAT, (0.45, 1.7), R(90))
    for k, frac in enumerate((0.3, 0.48, 0.66, 0.84)):                          # L55 "One, two, three, four" again
        f = fr('count4_again', frac)
        if k == 3:                                                              # ...four = behind Lily, not the chair
            sit(theo, f, SEAT, (0.45, 1.7), R(90), Head=(0, -6, 0), Upperarm_R=(96, 0, 0), Uppertorso=(0, -4, 0))
        elif tgt[k] is None:
            sit(theo, f, SEAT, (0.45, 1.7), R(90), Head=(10, 0, 0), Upperarm_R=(40, 0, 30))
        else:
            ang = math.degrees(math.atan2(tgt[k][1] - 1.7, -(tgt[k][0] - 0.45)))
            sit(theo, f, SEAT, (0.45, 1.7), R(90), Head=(0, ang * 0.6, 0), Upperarm_R=(88, 0, 0), Uppertorso=(0, ang * 0.4, 0))
    face(mom, fr('mom_chair'), 'uneasy')
    sit(mom, fr('mom_chair'), SEAT, (-0.4, 2.55), R(180), Head=(18, -22, 0))
    sit(theo, fr('not_chair'), SEAT, (0.45, 1.7), R(90), Head=(0, -4, 0), Upperarm_R=(96, 0, 0))
    face(theo, fr('not_chair'), 'neutral')
    sit(theo, fr('behind_me'), SEAT, (0.45, 1.7), R(90), Head=(0, -4, 0), Upperarm_R=(96, 0, 0))
    face(lily, fr('behind_me'), 'scared'); face(lily, fr('behind_me', 0.6), 'terrified')
    sit(lily, fr('behind_me'), SEAT, (-1.25, 1.7), R(-90), Head=(0, 0, 0))
    sit(lily, fr('behind_me', 0.7), SEAT, (-1.25, 1.7), R(-90), Head=(0, -34, 0))
    u = TW.unseen('uK', (-1.95, 1.75, 0.0), h=1.95)                              # the one behind her: a shadow on the wall
    TW.vis(u, [(fr('behind_me'), END)])
    hz.light('SPOT', 'kshadowkey', (0.9, 1.75, 1.6), 260, (1.0, 0.85, 0.65), rot=(0, R(-90), 0), spot=60, blend=0.3, shadow_soft=0.04)
    energy('kshadowkey', [(1, 0), (fr('behind_me'), 900)]); energy('kfront', [(1, 140), (fr('behind_me'), 45)]); constant_all(D.objects['kfront'].data); constant_all(D.objects['kshadowkey'].data)
    # evening -> morning
    sw = D.objects['ksunwin'].data
    for f, e, c in ((1, 120, (1.0, 0.6, 0.35)), (fr('breakfast'), 900, (1.0, 0.95, 0.88))):
        sw.energy = e; sw.color = c; sw.keyframe_insert('energy', frame=f); sw.keyframe_insert('color', frame=f)
    energy('kpendant', [(1, 70), (fr('breakfast'), 20)])
    for idb in (sw, D.objects['kpendant'].data):
        constant_all(idb)
    A.sky_world(top=(0.2, 0.3, 0.7), horizon=(1.0, 0.7, 0.5), strength=0.8)


def build_BR():
    A.bedroom('b', kid_posters=True)
    q = D.objects.get('bquilt')
    if q:                                                    # covers thrown back
        q.location.y -= 0.0; q.scale.y *= 0.55; q.location.y += 0.35 if q.location.y < 3 else -0.35
        q.rotation_euler[0] = R(8)
    pil = D.objects.get('bpillow')
    hz.cube('bootmat', (0.55, 2.3, 0.006), (0.55, 0.32, 0.012), hz.mat('bootmatm', (0.25, 0.32, 0.55), 0.95))
    dust = hz.mat('bootdust', (0.42, 0.42, 0.5), 0.95)
    for sx in (-0.11, 0.11):                                   # where the boots stood: two clean outlines
        hz.cube('bootspot%g' % sx, (0.55 + sx, 2.3, 0.0135), (0.12, 0.22, 0.002), dust)
    hz.light('AREA', 'bhall', (2.3, 4.0, 1.6), 60, (1.0, 0.75, 0.45), size=0.8, rot=(R(90), 0, R(90)))
    hz.light('AREA', 'bmoonfill', (-0.6, 5.2, 1.8), 90, (0.55, 0.6, 1.0), size=1.2, rot=(R(-80), 0, 0))
    hz.light('AREA', 'bfront', (0.0, -1.5, 1.8), 40, (0.6, 0.65, 1.0), size=3.0, rot=(R(80), 0, 0))
    A.sky_world(top=(0.04, 0.05, 0.16), horizon=(0.15, 0.15, 0.3), strength=0.8)


def build_PK():
    TW.park('pk')
    sun = hz.light('SUN', 'pkmoon', (0, 0, 20), 0.9, (0.6, 0.6, 1.0), rot=(R(62), 0, R(-30)))
    sun.data.angle = R(4.0)
    hz.light('AREA', 'pkskyfill', (0, -9, 9), 220, (0.5, 0.5, 1.0), size=16, rot=(R(32), 0, 0))
    long_ = hz.light('SPOT', 'pklong', (2.6, -3.6, 2.9), 420, (1.0, 0.7, 0.42), rot=(R(45), 0, R(36)), spot=55, blend=0.4, shadow_soft=0.05)
    A.sky_world(top=(0.06, 0.07, 0.22), horizon=(0.55, 0.32, 0.42), strength=1.0)
    TW.display('dP', (-1.15, 0.0), z=1.5); TW.display('dP2', (-1.15, 0.0), z=1.5, face=-1)
    cnt = [(1, 2), (fr('pk_three'), 3), (fr('pk_four'), 4), (fr('pk_five'), 5), (fr('pk_six'), 6), (fr('pk_seven'), 7),
           (fr('pk_eight', 0.55), 8), (fr('pk_7'), 7), (fr('pk_5'), 5), (fr('pk_2'), 2)]
    TW.digits('dP', cnt); TW.digits('dP2', cnt)
    # the light gets dimmer with every number; the pool shrinks
    sp = D.objects['pkLsl'].data
    for f, e, sz in ((1, 900, 95), (fr('pk_four'), 760, 86), (fr('pk_five'), 600, 76), (fr('pool_shrinks'), 560, 70), (fr('pk_six'), 470, 64),
                     (fr('pk_seven'), 400, 60), (fr('pk_eight', 0.55), 330, 56), (fr('pk_7'), 420, 62), (fr('pk_5'), 560, 74), (fr('pk_2'), 820, 92)):
        sp.energy = e; sp.spot_size = R(sz); sp.keyframe_insert('energy', frame=f); sp.keyframe_insert('spot_size', frame=f)
    constant_all(sp)
    energy('pklong', [(1, 420), (fr('pk_five'), 330), (fr('pk_seven'), 260), (fr('pk_eight', 0.55), 220), (fr('pk_5'), 330)])
    constant_all(D.objects['pklong'].data)
    # them: one is already with Theo (2), the rest arrive one per number, and leave with Dad
    ring = [(0.55, 0.85), (-0.9, 0.7), (1.0, -0.2), (-0.2, 1.15), (0.95, 0.75), (-1.0, -0.15), (0.3, -0.9)]
    arrive = [1, fr('pk_four'), fr('pk_five'), fr('pk_six'), fr('pk_seven'), fr('pk_eight', 0.55), fr('pk_eight', 0.55)]
    leave = [fr('pk_2'), fr('pk_7'), fr('pk_5'), fr('pk_5'), fr('pk_2'), fr('pk_2'), fr('pk_7')]
    for i, ((x, y), f0, f1) in enumerate(zip(ring, arrive, leave)):
        u = TW.unseen('u%d' % i, (x, y, 0.0), h=1.9 + 0.12 * (i % 3), rz=R(30 * i))
        TW.vis(u, [(f0, f1 - 1)])
    # breath behind Lily's ear (L30): three soft puffs
    bm = hz.mat('breath', (1, 1, 1), 0.9); bm.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.1
    puffs = [hz.sphere('puff%d' % i, (-0.58, 0.1, 1.2), 0.035, bm) for i in range(3)]
    for p in puffs:                                          # QC: the puffs read as a smudge on her hair; sound carries the breath
        p.hide_render = True
    for i, p in enumerate(puffs[:0]):
        f0 = fr('ear', 0.15 + 0.25 * i)
        p.scale = (0.3, 0.3, 0.3); p.keyframe_insert('scale', frame=f0)
        p.location = (-0.58, 0.1, 1.2); p.keyframe_insert('location', frame=f0)
        p.scale = (1.6, 1.6, 1.2); p.keyframe_insert('scale', frame=f0 + 16)
        p.location = (-0.5, 0.0, 1.24); p.keyframe_insert('location', frame=f0 + 16)
        TW.vis([p], [(f0, f0 + 16)])
    # cast
    lily = spawn('lily', 'kid', (-10.0, -1.6, 0.04), R(-90))
    theo = spawn('theo', 'theo', (0.25, -0.1, 0.04), R(180))
    pell = spawn('pell', 'pell', (13.6, 9.0, 0.04), R(215))
    dad = spawn('dad', 'dad', (40, 40, -60), 0.0)
    at(dad, 1, (40, 40, -60), 0.0)
    dad.rig.scale = tuple(v * 1.1 for v in dad.rig.scale)        # "a tall shape"
    boo = hz.ghost_mascot('boo', (0, 0, 0), height=0.26)
    hw = (TW.hand_world(theo, 'L') + TW.hand_world(theo, 'R')) / 2
    TW.attach(boo, theo, 'Uppertorso', Vector((0.25, -0.1 - 0.2, 0.04 + 3.0 * theo.stud)))
    face(theo, 1, 'neutral')
    tremble(theo, 1, fr('pk_eight'), dict(Head=(4, 0, 0), Upperarm_L=(44, 0, -16), Upperarm_R=(44, 0, 16)), 0.6, every=4)
    # L22 Lily runs across the park; L25 into the light; L26 freezes mid-step
    walk(lily, fr('drone_run'), fr('drone_run', 1.0), (-10.0, -1.6, 0.04), (-4.0, -1.4, 0.04), run=True)
    at(lily, fr('theo_frozen'), (-20, -20, -60), 0.0)
    walk(lily, fr('run_in'), fr('run_in', 0.62), (-3.4, -1.3, 0.04), (-0.35, -0.25, 0.04), run=True)
    at(lily, fr('run_in', 0.62) + 1, (-0.35, -0.25, 0.04), R(160))
    face(lily, fr('drone_run'), 'scared'); face(lily, fr('run_in', 0.66), 'terrified')
    pose(lily, fr('run_in', 0.62) + 1, Upperleg_L=(26, 0, 0), Upperleg_R=(-18, 0, 0), Upperarm_L=(-20, 0, 0), Upperarm_R=(24, 0, 0))
    tremble(lily, fr('lily_freeze'), fr('whisper'), dict(Upperleg_L=(26, 0, 0), Upperleg_R=(-18, 0, 0), Upperarm_L=(-20, 0, 0), Upperarm_R=(24, 0, 0)), 0.7)
    # L27 whisper (head toward Theo), then stillness
    base = dict(Upperleg_L=(10, 0, 0), Upperleg_R=(-6, 0, 0), Upperarm_L=(8, 0, 0), Upperarm_R=(10, 0, 0))
    tremble(lily, fr('whisper'), fr('ear'), dict(base, Head=(6, 40, 0)), 0.5)
    face(lily, fr('whisper'), 'scared'); face(lily, fr('whisper', 0.5), 'blink'); face(lily, fr('whisper', 0.5) + 3, 'scared')
    tremble(lily, fr('ear'), fr('lily_real'), dict(base, Head=(0, -4, 0)), 0.9)
    face(lily, fr('ear', 0.25), 'terrified')
    # L33 Mr. Pell far across the park; his bell rings once - then he is gone
    pose(pell, 1, Head=(0, 0, 0), Upperarm_R=(30, 0, 0)); face(pell, 1, 'scared')
    pose(pell, fr('pell_far', 0.25), Upperarm_R=(60, 0, 8)); pose(pell, fr('pell_far', 0.3), Upperarm_R=(48, 0, -6))
    hide_char(pell, [(1, fr('pell_far', 0.62))])
    # L35 Theo counts with the lamp (mouth alternates); L38 calm
    for k, f in enumerate(range(fr('theo_cu'), fr('theo_cu', 1.0), 5)):
        face(theo, f, 'scared' if k % 2 else 'neutral')
    face(theo, fr('pk_eight'), 'neutral'); face(theo, fr('theo_low'), 'neutral')
    tremble(theo, fr('pk_eight'), END, dict(Head=(-6, 0, 0), Upperarm_L=(44, 0, -16), Upperarm_R=(44, 0, 16)), 0.25, every=6)
    face(lily, fr('lily_cu_pk'), 'scared')
    # L43 a tall shape in Dad's jacket steps into the light (from the dark behind the swings)
    walk(dad, fr('dad_enters'), fr('dad_enters', 0.85), (0.9, 3.8, 0.04), (0.55, 0.55, 0.04))
    at(dad, fr('dad_enters', 0.85) + 1, (0.55, 0.55, 0.04), R(180))
    face(dad, 1, 'neutral')
    face(lily, fr('lily_real'), 'uneasy'); face(lily, fr('lily_real', 0.5), 'blink'); face(lily, fr('lily_real', 0.5) + 3, 'scared')
    at(lily, fr('lily_real'), (-0.35, -0.25, 0.04), R(160))
    pose(lily, fr('lily_real'), Head=(-10, 28, 0), **{k: v for k, v in base.items()})
    # L46 he looks into the dark (faces -Y, his back to us); L47 his hand on Theo's head
    at(dad, fr('dad_ots'), (0.6, 0.3, 0.04), R(180)); pose(dad, fr('dad_ots'), Head=(-6, 0, 0))
    pose(dad, fr('dad_hand'), Head=(14, 0, 0), Upperarm_R=(72, 0, 0))
    at(dad, fr('dad_hand'), (0.62, 0.05, 0.04), R(130))
    # L48 he walks out of the light; the dark goes with him
    walk(dad, fr('dad_leaves'), fr('dad_leaves', 1.0), (0.6, 0.0, 0.04), (0.6, -5.5, 0.04))
    at(dad, fr('pk_7'), (40, 40, -60), 0.0)


{'ST': build_ST, 'KT': build_KT, 'BR': build_BR, 'PK': build_PK}[PLACE]()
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
    print('FAST', fastlook.optimise(sc, skip_prefix=('dA', 'dB', 'dC', 'dP', 'd_')), flush=True)
    fastlook.render_ranges([(max(s['f0'], o['start'] or 1), min(s['f1'], o['end'] or END)) for s in MINE
                            if min(s['f1'], o['end'] or END) >= max(s['f0'], o['start'] or 1)], o['out'])
else:
    for s in MINE:
        hz.render_range(max(s['f0'], o['start'] or 1), min(s['f1'], o['end'] or END), o['out'], 1)
