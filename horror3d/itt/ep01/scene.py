"""IN THIS TOWN - EP01 'THE GUEST' (Ashwood), v2 = R6 cast (r6.py; v1 Folk-rig version kept as scene_v1_folk.py).
1080x1920, 30 fps, ~97 s, timed to vo/timing.json.
Render: python scene.py -- --start 1 --end 2911 --out frames        stills: -- --stills 0.5,5,10 --pct 25
Every shot below is keyed to a VO line start (S['L09'] etc.)."""
import sys, os, math, json, time
T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
import bpy, hz, r6, ashwood as A
from hz import T
from mathutils import Vector
R = math.radians
D = bpy.data
o = hz.cli()

TM = {l['key']: l for l in json.load(open(os.path.join(HERE, 'vo', 'timing.json')))['lines']}
S = {k: v['start'] for k, v in TM.items()}
E = {k: v['start'] + v['dur'] for k, v in TM.items()}
END = 97.0
PH = lambda k: os.path.join(HERE, 'assets', 'ph_%s.png' % k)

sc = hz.new_scene(spp=14, look='AgX - Punchy', exposure=0.3)       # v2: brighter (owner: not too dark)
sc.cycles.adaptive_threshold = 0.03          # measured: same picture as spp 24 / 0.02 (mean diff 0.3/255), ~40% faster
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
sc.render.motion_blur_position = 'START'

# ------------------------------------------------------------------ world + sun (keyed per shot)
bg = A.sky_world((0.25, 0.45, 0.85), (0.95, 0.72, 0.5), 1.0)
wn, wl = sc.world.node_tree.nodes, sc.world.node_tree.links
tint = wn.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'; tint.inputs['Factor'].default_value = 1.0
src = bg.inputs['Color'].links[0].from_socket
wl.new(src, tint.inputs['A']); wl.new(tint.outputs['Result'], bg.inputs['Color'])
sun = hz.light('SUN', 'sun', (0, 0, 20), 3.0, (1, 0.82, 0.62), rot=(R(55), 0, R(-35)))
sun.data.angle = R(2)

LOOKS = {   # world tint, world strength, sun energy, sun colour, sun rotation
    'day':   ((1, 1, 1), 1.0, 3.2, (1, 0.84, 0.64), (R(52), 0, R(-35))),
    'gold':  ((1, 0.9, 0.8), 0.8, 2.6, (1, 0.62, 0.35), (R(72), 0, R(-50))),
    'dusk':  ((0.42, 0.42, 0.85), 0.85, 0.6, (1, 0.5, 0.3), (R(80), 0, R(-60))),
    'night': ((0.1, 0.13, 0.3), 0.08, 0.0, (0.5, 0.6, 1), (R(60), 0, 0)),
    'inside': ((0.7, 0.7, 0.85), 0.35, 0.0, (1, 1, 1), (R(60), 0, 0)),
    'morning': ((1, 0.95, 0.9), 0.8, 0.0, (1, 1, 1), (R(60), 0, 0)),
}


def look(t, name):
    tn, ws, se, sc_, sr = LOOKS[name]
    f = T(t)
    sk = tint.inputs['B']; sk.default_value = tuple(tn) + (1,); sk.keyframe_insert('default_value', frame=f)
    st = bg.inputs['Strength']; st.default_value = ws; st.keyframe_insert('default_value', frame=f)
    hz.key_energy(sun, f, se)
    sun.data.color = sc_; sun.data.keyframe_insert('color', frame=f)
    hz.key(sun, 'rotation_euler', f, Vector(sr), 'CONSTANT')


def vis_tree(root, spans):
    """key a hierarchy's visibility: visible only inside the [t0, t1) spans"""
    st, objs = [root], []
    while st:
        x = st.pop(); objs.append(x); st.extend(x.children)
    for ob in objs:
        hz.key_hide(ob, 1, True)
        for a, b in spans:
            hz.key_hide(ob, T(a), False); hz.key_hide(ob, T(b), True)


# ------------------------------------------------------------------ SETS (local coordinates, far apart)
OFF = dict(porch=(0, 0, 0), yard2=(2000, 0, 0), shop=(0, 2000, 0), bed=(2000, 2000, 0), kit=(-2000, 0, 0))
with A.Set('porch', OFF['porch']):
    A.house('h', night=True, lit=('DL', 'DR', 'L'), porch_lamp=False)
    A.yard('y')
    A.streetlight('sl', -5.5, -1.6, True, energy=900)
    A.radio_tower('tw', (-34, 90, 6))
    porch_bulb = hz.light('POINT', 'porchlamp', (0.85, 6.6, 2.5), 0, (1, 0.7, 0.35), 0.05)
sl = D.objects['slsl']
with A.Set('yard2', OFF['yard2']):
    A.house('g', wall_c=(0.75, 0.6, 0.25), roof_c=(0.12, 0.12, 0.14), door_c=(0.1, 0.25, 0.4))
    A.yard('z', season='summer', seed=9)
with A.Set('shop', OFF['shop']):
    SH = A.photo_shop('s', wall_imgs=[PH(k) for k in ('wed', 'bd8', 'school', 'y1987', 'bd10', 'wed', 'school', 'bd9')])
    D.objects['shero_gl'].hide_render = True
    # the rules board on the left wall (faces +X)
    board = hz.cube('rboard', (-2.93, 3.45, 1.62), (0.04, 1.2, 1.25), hz.mat_wood('rbw', (0.2, 0.12, 0.06), (0.1, 0.05, 0.02), plank=4, axis='X'), bevel=0.01)
    paper = hz.cube('rpaper', (-2.905, 3.45, 1.62), (0.01, 1.08, 1.12), hz.mat('rpap', (0.86, 0.82, 0.7), 0.8))
    ink, red = hz.mat('ink', (0.04, 0.03, 0.03), 0.6), hz.mat('redink', (0.6, 0.03, 0.02), 0.5)
    rot = (R(90), 0, R(90))
    F = A.font('DejaVuSerif-Bold.ttf')
    A.text('r0', 'RULES OF ASHWOOD', (-2.895, 3.45, 2.06), 0.085, red, rot, font=F)
    A.text('r1', '1. NEVER TAKE A PHOTO\n    AFTER DARK', (-2.895, 3.43, 1.82), 0.062, ink, rot, font=F)
    A.text('r2', '2. NEVER LOOK FOR HIM\n    IN THE ROOM', (-2.895, 3.43, 1.55), 0.062, ink, rot, font=F)
    A.text('r3', '3. NEVER LET HIM\n    REACH THE FRONT', (-2.895, 3.43, 1.28), 0.062, ink, rot, font=F)
    A.text('r4', '- E. PELL', (-2.895, 3.7, 1.1), 0.05, red, rot, font=F)
with A.Set('bed', OFF['bed']):
    BD = A.bedroom('b')
    BD['moon'].data.energy = 420
    BD['fill'].data.energy = 14; BD['fill'].data.color = (0.55, 0.45, 1.0)
    hz.key_energy(BD['lamp'], 1, 0)
    hz._bsdf(BD['shade']).inputs['Emission Strength'].default_value = 0.0
with A.Set('kit', OFF['kit']):
    KT = A.kitchen('k')
    D.objects['kfill'].data.energy = 150; D.objects['ksunwin'].data.energy = 750     # v2: bright 'normal' morning
    hz.light('AREA', 'kbounce', (1.2, 0.6, 1.6), 60, (1.0, 0.9, 0.8), 2.0, rot=(R(80), 0, R(-30)))
    # fridge photo (the new family photo) under a magnet
    facecu = A.print_card('facecu', PH('final_cu'), (-2.48, 0.8, 1.5), 0.27, aspect=16 / 9, rot=(R(90), 0, R(90)), border=0.0)
    fridge_ph = A.print_card('fridgeph', PH('final'), (1.72, 3.292, 1.45), 0.3, rot=(R(90), R(3), 0), border=0.015)
    hz.sphere('fmag', (1.72, 3.28, 1.6), 0.025, hz.mat('fmagm', (0.95, 0.2, 0.3), 0.3), scale=(1, 0.5, 1))
    # album on the table (left) + cake (right)
    pg = hz.mat('albpage', (0.12, 0.1, 0.09), 0.7)
    hz.cube('album', (-0.62, 1.66, 0.785), (0.62, 0.44, 0.03), hz.mat('albcov', (0.35, 0.05, 0.05), 0.5), bevel=0.005)
    for sx in (-1, 1):
        hz.cube('albp%d' % sx, (-0.62 + sx * 0.152, 1.66, 0.802), (0.295, 0.42, 0.008), pg, rot=(0, R(-sx * 2), 0))
    ALB = {}
    for i, (k, x, y, rz) in enumerate((('bd8', -0.77, 1.75, 3), ('bd9', -0.77, 1.57, -2), ('bd10', -0.47, 1.75, -3), ('bd11', -0.47, 1.57, 2))):
        ALB[k] = A.print_card('alb_' + k, PH(k), (x, y, 0.81), 0.115, rot=(0, 0, R(rz)), border=0.006)
    hz.cube('albempty', (-0.47, 1.66, 0.807), (0.12, 0.09, 0.001), hz.mat('albcorner', (0.3, 0.28, 0.24), 0.7))   # (12 not glued yet)
    hz.cyl('plate', (-0.05, 1.62, 0.775), 0.16, 0.01, hz.mat('platem', (0.95, 0.95, 0.95), 0.2), 32)
    hz.cyl('cake', (-0.05, 1.62, 0.84), 0.12, 0.12, hz.mat('cakem', (0.95, 0.8, 0.85), 0.6), 32)
    hz.cyl('icing', (-0.05, 1.62, 0.905), 0.125, 0.015, hz.mat('icm', (0.95, 0.45, 0.6), 0.4), 32)
    flames = []
    for i in range(12):
        a = i * 2 * math.pi / 12
        x, y = -0.05 + math.cos(a) * 0.085, 1.62 + math.sin(a) * 0.085
        hz.cyl('cdl%d' % i, (x, y, 0.94), 0.005, 0.06, hz.mat('cdm%d' % (i % 3), ((0.3, 0.6, 0.95), (0.95, 0.9, 0.3), (0.6, 0.9, 0.5))[i % 3], 0.5), 8)
        flames.append(hz.sphere('fl%d' % i, (x, y, 0.982), 0.008, hz.mat_emit('flame', (1, 0.6, 0.2), 40), scale=(1, 1, 1.8)))
    candle = hz.light('POINT', 'candles', (-0.05, 1.62, 1.05), 6, (1, 0.6, 0.25), 0.08)
    KT['candle'] = candle

# ------------------------------------------------------------------ CASTS (R6 library, see lib/r6.py)
print('T', round(time.time() - T0, 1), '---- CASTS', flush=True)
V = 'R6C'
Av = lambda name, design, loc, rz=0.0, **ov: r6.Avatar(name, design, loc, rz, variant=V, **ov)
def prop_cam(name):
    c = hz.cube(name, (0, 0, 0), (0.15, 0.09, 0.1), hz.mat(name + 'm', (0.04, 0.04, 0.04), 0.3), bevel=0.012)
    l = hz.cyl(name + 'l', (0, -0.06, 0), 0.032, 0.05, hz.mat(name + 'lm', (0.6, 0.6, 0.62), 0.2, metal=1), 16, rot=(R(90), 0, 0))
    l.parent = c
    return c

with A.Set('c_hook', OFF['porch']):        # hook (also the L07 callback): she poses with Boo, his long hand at her shoulder
    kidH = Av('kidH', 'kid', (0.2, 5.0, 0.5), 0)
    booH = hz.ghost_mascot('booH', (0, 0, 0), 0.3, glow=0.05)
    kidH.hug(booH, 0.0)
    kidH.face(0.0, 'smile'); kidH.blink(1.6, 'smile')
    gH = Av('gH', 'guest', (0.38, 5.5, 0.5), 0)
    gH.pose(0.0, head=(14, 0, 8), torso=(8, 0, 0), arm_l=(4, 2, 0))
    gH.reach(0.0, 'R', (0.42, 4.98, 1.32))
    gH.pose(2.2, head=(14, 0, 8)); gH.pose(3.2, head=(20, 0, -14))         # the head tilts as we reach his face
    gH.face(0.0, 'neutral')
    gH.pose(S['L07'], head=(14, 0, 8)); gH.pose(S['L07'] + 1.6, head=(24, 0, 20))
    gH.face(S['L07'] + 0.9, 'smile')                                         # rule 3: he grins
    kidH.face(S['L07'], 'smile'); kidH.blink(S['L07'] + 1.2, 'smile')
with A.Set('c_street', OFF['porch']):      # the Guest alone under the streetlight; on 'the Guest' he turns and grins
    gS = Av('gS', 'guest', (-4.35, -2.35, 0), R(-10))
    gS.pose(0.0, head=(4, 0, 0), arm_l=(2, 1, 0), arm_r=(2, 1, 0))
    gS.pose(S['L03'] + 1.6, head=(4, 0, 0))
    gS.pose(S['L03'] + 2.5, head=(12, -30, 24))
    gS.face(0.0, 'neutral'); gS.face(S['L03'] + 2.45, 'smile')
with A.Set('c_rule1', OFF['porch']):       # a neighbour lowers her camera when the streetlights come on
    momR = Av('momR', 'mom', (-2.6, 0.9, 0), R(160), tex='nbr', hair=(0.08, 0.05, 0.03))
    camR = prop_cam('camR'); momR.hold(camR, 'R', (0, 0, -0.06))
    t0 = S['L05']
    momR.face(t0, 'neutral')
    for t in (t0, t0 + 0.75):
        momR.reach(t, 'R', (-2.5, 0.52, 1.42)); momR.reach(t, 'L', (-2.7, 0.52, 1.42))
        momR.pose(t, head=(6, 0, 0))
    momR.reach(t0 + 1.15, 'R', (-2.42, 0.62, 0.7)); momR.reach(t0 + 1.15, 'L', (-2.85, 0.7, 0.7))
    momR.face(t0 + 0.8, 'worried'); momR.pose(t0 + 1.0, head=(-6, 30, 0)); momR.face(t0 + 1.3, 'dread')
with A.Set('c_bday', OFF['porch']):        # her 12th birthday
    kidB = Av('kidB', 'kid', (0.0, 4.48, 0.25), 0)
    booB = hz.ghost_mascot('booB', (0, 0, 0), 0.3)
    kidB.hug(booB, 0.0)
    momB = Av('momB', 'mom', (0.25, 0.9, 0), R(180))
    camB = prop_cam('camB'); momB.hold(camB, 'R', (0, 0, -0.06))
    dadB = Av('dadB', 'dad', (1.1, 0.7, 0), R(200))
    t0 = S['L09']
    kidB.face(t0, 'smile'); kidB.blink(t0 + 2.0, 'smile')
    for t in (t0, t0 + 1.2):
        momB.reach(t, 'R', (0.34, 1.22, 1.44)); momB.reach(t, 'L', (0.16, 1.22, 1.44))
    momB.pose(t0, head=(4, 0, 0)); momB.face(t0, 'smile')
    dadB.face(t0, 'smile')
    t1 = S['L15']                          # mom hesitates, dad steps in
    momB.reach(t1, 'R', (0.4, 1.1, 0.75)); momB.reach(t1, 'L', (0.1, 1.1, 0.72))
    momB.face(t1, 'worried')
    for i, yaw in enumerate((-16, 16, -14, 12, 0)):
        momB.pose(t1 + 0.4 + i * 0.3, head=(-4, yaw, 0))
    dadB.face(t1, 'neutral')
    dadB.gait(t1 + 0.2, t1 + 1.4, (1.1, 0.7, 0), (0.85, 1.22, 0))
    dadB.place(t1 + 1.6, None, R(230), 'CONSTANT')
    dadB.reach(t1 + 1.5, 'R', (0.7, 1.2, 1.1))
    dadB.reach(t1 + 2.1, 'R', (0.45, 1.0, 1.2))       # hand on her shoulder
    dadB.face(t1 + 2.0, 'sad'); dadB.pose(t1 + 2.2, head=(8, 24, 0))
    momB.face(t1 + 3.2, 'sad')
    t2 = S['L16']                          # the photo without him
    momB.place(t2, (0.25, 0.9, 0), R(180))
    for t in (t2, t2 + 1.1):
        momB.reach(t, 'R', (0.34, 1.22, 1.44)); momB.reach(t, 'L', (0.16, 1.22, 1.44))
    momB.face(t2, 'uneasy')
    dadB.place(t2, (1.6, 1.1, 0), R(195)); dadB.face(t2, 'worried')
    kidB.face(t2, 'uneasy'); kidB.face(t2 + 1.5, 'smile')
with A.Set('c_shop', OFF['shop']):
    pell = Av('pell', 'pell', (-0.6, 2.7, 0), 0)
    kidS = Av('kidS', 'kid', (-0.35, 1.2, 0), R(180))
    loupe = hz.cyl('loupe', (0, 0, 0), 0.025, 0.045, hz.mat('loupem', (0.08, 0.08, 0.08), 0.3), 16)
    pell.hold(loupe, 'R', (0, 0, -0.04))
    burn = A.print_card('burnph', PH('bd9'), (0, 0, 0), 0.12, border=0.006)
    old = A.print_card('oldph', PH('y1987'), (-0.62, 2.0, 1.077), 0.15, rot=(0, 0, R(4)), border=0.01)
    held = A.print_card('heldph', PH('bd12'), (-0.25, 1.75, 1.047), 0.13, rot=(0, 0, R(176)), border=0.007)
    t0 = S['L08']                          # Pell checks a print with the loupe, then burns it
    kidS.place(0, (-0.35, -3.0, 0), R(180))
    pell.face(t0, 'suspicious')
    pell.pose(t0, head=(22, 0, 0), torso=(10, 0, 0))
    pell.reach(t0, 'R', (-0.95, 2.5, 1.3)); pell.pose(t0, arm_l=(28, 4, 0))
    pell.blink(t0 + 1.4, 'suspicious'); pell.face(t0 + 2.3, 'angry')
    pell.hold(burn, 'L', (0, 0, -0.07), (R(90), 0, 0))
    tb = S['L08'] + 3.3
    pell.pose(tb, head=(20, 0, 0), torso=(8, 0, 0))
    pell.place(t0, (-0.6, 2.7, 0), 0, 'CONSTANT')
    pell.place(tb, (0.9, 2.65, 0), R(10), 'CONSTANT')
    pell.reach(tb, 'L', (1.12, 2.1, 1.45), interp='CONSTANT')
    pell.reach(tb + 1.0, 'L', (1.16, 2.04, 1.15))
    pell.reach(tb + 1.8, 'L', (1.18, 2.02, 0.95))
    for f_ in SH['flames']:
        hz.key_hide(f_, 1, True); hz.key_hide(f_, T(tb + 1.6), False); hz.key_hide(f_, T(E['L08'] + 0.6), True)
    vis_tree(burn, [(S['L08'], tb + 2.0)])
    pell.face(tb, 'angry'); pell.face(tb + 1.9, 'sad')
    fire = SH['fire']
    hz.key_energy(fire, 1, 0); hz.key_energy(fire, T(tb + 1.6), 0)
    for i in range(int((E['L08'] + 0.6 - tb - 1.6) * 15)):        # flicker (deterministic)
        t = tb + 1.6 + i / 15
        hz.key_energy(fire, T(t), 9 + 7 * math.sin(i * 1.7) + 5 * math.sin(i * 3.1 + 1), 'LINEAR')
    hz.key_energy(fire, T(E['L08'] + 0.7), 0)
    hz.key_emit(SH['coals'], T(tb + 1.6), 0); hz.key_emit(SH['coals'], T(tb + 1.7), 6); hz.key_emit(SH['coals'], T(E['L08'] + 0.7), 0)
    t3 = S['L17']                          # she brings the photo; Pell does not smile
    pell.place(t3, (-0.4, 2.7, 0), 0, 'CONSTANT')
    kidS.place(t3, (-0.3, 1.25, 0), R(180), 'CONSTANT')
    kidS.face(t3, 'happy'); pell.face(t3, 'neutral')
    kidS.reach(t3, 'R', (-0.25, 1.65, 1.05)); kidS.reach(t3 + 0.7, 'R', (-0.27, 1.8, 1.05))
    kidS.reach(t3 + 1.3, 'R', (-0.2, 1.5, 0.5))
    pell.pose(t3, head=(22, 0, 0), torso=(6, 0, 0))
    pell.reach(t3, 'R', (-0.2, 2.25, 1.04)); pell.reach(t3, 'L', (-0.6, 2.25, 1.04))
    pell.face(t3 + 1.6, 'worried')
    pell.pose(t3 + 1.8, head=(4, 0, 0), torso=(0, 0, 0))
    kidS.face(t3 + 1.9, 'confused')
    t4 = S['L18']                          # 'then where is he?'
    pell.talk(t4, E['L18'], rest='worried')
    pell.pose(t4, head=(2, 0, 0), torso=(0, 0, 0))
    pell.pose(E['L18'] - 1.6, head=(-6, 0, 0), torso=(16, 0, 0))   # leans in
    pell.face(E['L18'], 'scared')
    t5 = S['L19']
    pell.pose(t5, head=(24, 0, 0), torso=(8, 0, 0))
    pell.reach(t5, 'L', (-0.95, 2.2, 0.95)); pell.reach(t5 + 1.0, 'L', (-0.72, 2.1, 0.98)); pell.reach(t5 + 1.8, 'L', (-0.9, 2.35, 1.0))
    vis_tree(old, [(t5 + 0.95, S['L21'])])
    pell.face(t5, 'sad')
    kidS.place(t5, (-0.5, 1.3, 0), R(180), 'CONSTANT')
    kidS.face(S['L20'], 'worried'); kidS.face(S['L20'] + 1.3, 'horrified'); kidS.blink(S['L20'] + 2.4, 'horrified')
    kidS.pose(S['L20'] + 1.3, head=(14, 0, 0))
    kidS.reach(S['L20'], 'R', (-0.45, 1.7, 1.02)); kidS.reach(S['L20'], 'L', (-0.62, 1.7, 1.02))
    kidS.tremble(S['L20'] + 1.4, S['L21'] - 0.1, amp=1.2, arms=False)
with A.Set('c_bed', OFF['bed']):           # L06 + L21-L25 (L21-L25 = the approved R6 demo choreography)
    hz.light('AREA', 'violet', (0.8, 1.6, 2.45), 40, (0.6, 0.42, 1.0), 1.6)
    hz.light('POINT', 'nightlight', (1.9, 4.3, 0.25), 6, (1.0, 0.55, 0.25), 0.05)
    hz.sphere('nl', (1.9, 4.42, 0.25), 0.04, hz.mat_emit('nlm', (1, 0.6, 0.3), 8))
    hz.plane('outside', (-0.6, 5.4, 1.5), (4, 3), hz.mat_emit('outm', (0.12, 0.16, 0.42), 1.0), rot=(R(90), 0, 0))
    hz.cube('frontwall', (0, -0.05, 1.3), (4.0, 0.1, 2.6), D.materials['bwp'])
    quilt = hz.cube('quiltR6', (-0.48, 3.1, 0.8), (1.55, 1.12, 0.16), D.materials['bquilt'], bevel=0.06)
    lily = Av('lily', 'kid', (0, 0, 0), 0.0)
    gN = Av('gN', 'guest', (0.05, 4.2, 0), R(-44))
    boo = hz.ghost_mascot('booN', (-1.3, 2.72, 0.7), 0.26, rot_z=R(-60))
    lily.arm.rotation_mode = 'XYZ'
    def lie(t):
        f = T(t)
        lily.arm.location = (-0.27, 3.1, 0.7); lily.arm.keyframe_insert('location', frame=f)
        lily.arm.rotation_euler = (R(-90), 0, R(90)); lily.arm.keyframe_insert('rotation_euler', frame=f)
        quilt.location = (-0.48, 3.1, 0.8); quilt.keyframe_insert('location', frame=f)
    def sit(t):
        f = T(t)
        lily.arm.location = (-1.38, 3.1, 0.08); lily.arm.keyframe_insert('location', frame=f)
        lily.arm.rotation_euler = (0, 0, R(90)); lily.arm.keyframe_insert('rotation_euler', frame=f)
        quilt.location = (-0.3, 3.1, 0.66); quilt.keyframe_insert('location', frame=f)
    PHS = PH('sleep')
    pol = A.print_card('pol', PHS, (2.12, 1.0, 0.004), 0.16, aspect=1.0, border=0.014, bottom=0.05, rot=(0, 0, R(95)), paper=(0.95, 0.95, 0.93))
    hz.key(pol, 'location', T(S['L22'] + 0.25), Vector((2.14, 1.0, 0.004)), 'BEZIER')
    hz.key(pol, 'location', T(S['L22'] + 1.35), Vector((1.6, 1.0, 0.004)), 'BEZIER')
    vis_tree(pol, [(S['L22'], S['L23'])])
    pol2 = A.print_card('pol2', PHS, (-0.86, 2.86, 1.02), 0.16, aspect=1.0, border=0.014, bottom=0.05, rot=(R(78), 0, R(-90)), paper=(0.95, 0.95, 0.93))
    vis_tree(pol2, [(S['L23'], S['L24'])])
    feet = [hz.cube('foot%d' % i, (2.32, 0.86 + i * 0.28, 0.04), (0.3, 0.13, 0.08), hz.mat('footm', (0.01, 0.01, 0.01), 0.3)) for i in range(2)]
    for f_ in feet:
        hz.key_hide(f_, 1, True); hz.key_hide(f_, T(S['L22']), False); hz.key_hide(f_, T(S['L22'] + 1.6), True)
    # L06: lying awake; he stands in the corner by the window (unseen by her)
    lie(0)
    lily.pose(0.0, head=(0, 0, 0), arm_l=(0, 0, 0), arm_r=(0, 0, 0), leg_l=(0, 0, 0), leg_r=(0, 0, 0))
    lily.face(S['L06'], 'uneasy'); lily.blink(S['L06'] + 0.9, 'uneasy')
    gN.pose(S['L06'], head=(30, 0, 12), torso=(10, 0, 0))
    gN.place(S['L06'], (0.05, 4.2, 0), R(-44), 'CONSTANT'); gN.place(S['L24'], (-1.62, 4.08, 0), R(17), 'CONSTANT')
    # L21 'That night, I heard it.'  lying awake; a click and a flash from the corner
    t1 = S['L21']
    lily.face(t1, 'neutral'); lily.blink(t1 + 0.55, 'neutral'); lily.face(t1 + 1.0, 'worried')
    lily.pose(t1 + 0.9, head=(0, 0, 0)); lily.pose(t1 + 1.35, head=(0, 0, -28))
    tf = S['L22'] - 0.75
    lily.face(tf, 'shock'); lily.pose(tf, head=(0, 0, -28)); lily.pose(tf + 0.12, head=(-6, 0, 8))
    cflash = hz.light('AREA', 'cornerflash', (-1.05, 4.3, 2.15), 0, (1, 1, 1), 0.15, rot=(R(55), 0, R(160)))
    hz.key_energy(cflash, 1, 0); hz.key_energy(cflash, T(tf), 1400); hz.key_energy(cflash, T(tf) + 2, 300); hz.key_energy(cflash, T(tf) + 5, 0)
    hz.key(boo, 'location', 1, Vector((-1.3, 2.72, 0.7)), 'CONSTANT')
    hz.key_energy(BD['hall'], 1, 0); hz.key_energy(BD['hall'], T(S['L22'] - 0.1), 160); hz.key_energy(BD['hall'], T(S['L23']), 0)
    # L23 sitting up, holding the polaroid
    t2 = S['L23']
    sit(t2)
    lily.pose(t2 - 1 / 30, arm_l=(0, 0, 0), arm_r=(0, 0, 0), leg_l=(0, 0, 0), leg_r=(0, 0, 0), head=(-6, 0, 8))
    lily.pose(t2, leg_l=(90, 0, 0), leg_r=(90, 0, 0), head=(14, 0, 0), arm_l=(70, -14, 0), arm_r=(72, -14, 0))
    lily.face(t2, 'scared'); lily.blink(t2 + 1.3, 'scared')
    lily.pose(t2 + 1.9, head=(14, 0, 0)); lily.pose(t2 + 2.5, head=(2, 0, 22)); lily.face(t2 + 2.4, 'dread')
    hz.key(boo, 'location', T(t2), Vector((-1.62, 2.62, 0.68)), 'CONSTANT')
    # L24 'Rule two...' frozen, trembling; he is behind her, out of focus, head tilting toward her
    t3 = S['L24']
    lily.pose(t3, head=(4, 0, 0), arm_l=(40, -6, 0), arm_r=(40, -6, 0)); lily.face(t3, 'terrified')
    for i in range(12):
        lily.pose(t3 + 0.15 + i * 0.2, head=(4 + (i % 2) * 1.5, (-1) ** i * 1.2, 0))
    gN.pose(t3, head=(16, 0, 8)); gN.pose(t3 + 2.0, head=(22, 0, -6)); gN.pose(S['L25'], head=(30, 0, 12))
    gN.face(t3, 'neutral'); gN.face(t3 + 1.2, 'smile')
    # L25 'So I didn't look.'  eyes shut, she hugs Boo
    t4 = S['L25']
    lily.face(t4, 'blink'); lily.pose(t4, head=(28, 0, 0), arm_l=(62, 22, 0), arm_r=(62, 22, 0))
    hz.key(boo, 'location', T(t4), Vector((-1.02, 3.1, 0.9)), 'CONSTANT')
    hz.key(boo, 'rotation_euler', T(t4), Vector((0, 0, R(-90))), 'CONSTANT')
    lap = hz.light('AREA', 'lap', (-0.95, 2.85, 1.75), 0, (0.75, 0.8, 1.0), 0.6)
    hz.key_energy(lap, 1, 0); hz.key_energy(lap, T(S['L23']), 14); hz.key_energy(lap, T(S['L24']), 0)
    for ob in (lily.arm, quilt):
        for fc in hz._fcurves(ob.animation_data.action):
            if fc.data_path in ('location', 'rotation_euler'):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'CONSTANT'
    vis_tree(gN.arm, [(S['L06'], S['L07']), (tf, tf + 0.1), (S['L24'], S['L26'])])
for ob in D.objects:                       # the demo's bedroom dressing (nightstand off; it blocked the corner)
    if ob.name.startswith(('bnstand', 'bclock', 'blamp', 'bshade', 'bbulb')):
        ob.hide_render = True
BD['quilt'].hide_render = True
with A.Set('c_kit', OFF['kit']):
    kidK = Av('kidK', 'kid', (-0.05, 2.25, 0), 0)
    momK = Av('momK', 'mom', (2.35, 2.55, 0), R(-35))
    momK.place(0, (5.0, 0.5, 0), R(-35))
    kidK.place(0, (-0.05, 2.25, 0), 0)
    t0 = S['L14']                          # twelve candles
    kidK.face(t0, 'happy'); kidK.pose(t0, torso=(0, 0, 0), head=(0, 0, 0))
    kidK.pose(t0 + 0.8, torso=(20, 0, 0), head=(8, 0, 0)); kidK.face(t0 + 0.8, 'talk_o')
    kidK.face(t0 + 1.5, 'happy'); kidK.pose(t0 + 1.6, torso=(4, 0, 0), head=(0, 0, 0))
    for fl in flames:
        hz.key_hide(fl, 1, False); hz.key_hide(fl, T(t0 + 1.1), True)
    hz.key_energy(KT['candle'], 1, 6); hz.key_energy(KT['candle'], T(t0 + 1.1), 0)
    t1 = S['L26']                          # morning: she walks to the fridge
    kidK.gait(t1, t1 + 1.5, (-2.2, 0.55, 0), (0.75, 0.85, 0))          # round the table, then to the fridge
    kidK.gait(t1 + 1.5, t1 + 2.4, (0.75, 0.85, 0), (1.05, 2.5, 0))
    kidK.face(t1, 'neutral'); kidK.face(t1 + 2.0, 'confused')
    kidK.place(t1 + 2.45, None, R(200), 'BEZIER')
    kidK.pose(t1 + 2.5, head=(-4, 0, 0))
    t2 = S['L29']                          # mom by the fridge, happy
    momK.place(t2, (2.35, 2.55, 0), R(-35), 'CONSTANT')
    momK.face(t2, 'happy'); momK.talk(t2 + 0.1, E['L29'], rest='happy')
    momK.reach(t2, 'L', (1.85, 3.0, 1.15))
    kidK.place(t2, (1.15, 2.15, 0), R(108), 'CONSTANT'); kidK.face(t2, 'horrified')
    t3 = S['L30']                          # she screams; mom walks right through her
    kidK.face(t3, 'scream'); kidK.recoil(t3, face='scream')
    kidK.reach(t3 + 0.35, 'L', (1.05, 1.9, 1.4)); kidK.reach(t3 + 0.35, 'R', (1.3, 1.9, 1.4))
    kidK.tremble(t3 + 0.5, S['L31'] - 0.1, amp=1.5)
    momK.face(t3, 'happy')
    momK.reach(t3 + 1.5, 'L', (1.9, 2.4, 0.6))
    momK.gait(t3 + 1.6, t3 + 3.2, (2.35, 2.55, 0), (1.75, 0.2, 0))
    momK.place(t3 + 1.62, None, R(140), 'CONSTANT')
    momK.face(t3 + 1.6, 'smile')
with A.Set('c_y2', OFF['yard2']):          # another family's photo, years later: she is the extra one now
    fam = [Av('fa', 'dad', (0.75, 4.55, 0.25), R(-6), tex='fa', hair=(0.3, 0.2, 0.1)),
           Av('fm', 'mom', (-0.7, 4.55, 0.25), R(6), tex='fm'),
           Av('fk', 'kid', (0.05, 4.25, 0.25), 0, tex='fk', style='short', hair=(0.1, 0.06, 0.03))]
    fam[2].arm.scale = (0.88, 0.88, 0.88)
    for f_ in fam:
        f_.face(0.0, 'smile'); f_.blink(S['L31'] + 1.0, 'smile')
    fam[0].reach(0.0, 'R', (0.25, 4.25, 1.05)); fam[1].reach(0.0, 'L', (-0.2, 4.25, 1.0))
    tri = hz.mat('tripod', (0.05, 0.05, 0.05), 0.4)
    for i in range(3):
        a = R(i * 120)
        hz.cyl('trl%d' % i, (0.3 + math.cos(a) * 0.15, -2.0 + math.sin(a) * 0.15, 0.62), 0.012, 1.3, tri, 6, rot=(math.sin(a) * 0.23, -math.cos(a) * 0.23, 0))
    hz.cube('tricam', (0.3, -2.0, 1.33), (0.16, 0.1, 0.11), tri, bevel=0.01)
    hz.cyl('trilens', (0.3, -1.93, 1.33), 0.035, 0.06, hz.mat('trl', (0.5, 0.5, 0.52), 0.2, metal=1), 16, rot=(R(90), 0, 0))
    girl = Av('kidY', 'kid', (-6.8, 9.0, 0), R(25))
    booY = hz.ghost_mascot('booY', (0, 0, 0), 0.3)
    girl.hug(booY, 0.0)
    girl.face(0.0, 'sad'); girl.blink(S['L32'] + 0.4, 'sad')
    girl.pose(0.0, head=(10, 0, 8))

# ------------------------------------------------------------------ CAMERA + FLASH
print('T', round(time.time() - T0, 1), 'RA + FLASH', flush=True)
C = hz.Cam(lens=35, dof=True, fstop=4.0)
C.set_shake(0.0035, 0.8)
flash = hz.light('AREA', 'flash', (0, 0, 0), 0, (1, 1, 1), 0.12)
flash.parent = C.o
hz.key_energy(flash, 1, 0)


def fl(t, peak=2500, dur=0.3):
    f = T(t)
    hz.key_energy(flash, f - 1, 0); hz.key_energy(flash, f, peak, 'LINEAR')
    hz.key_energy(flash, f + max(2, int(dur * 30)), 0, 'LINEAR')


def stop(t, fstop):
    fstop = -fstop if fstop < 0 else max(fstop, 2.8)      # owner: no unnecessary blur; negative = deliberate shallow focus
    C.o.data.dof.aperture_fstop = fstop
    C.o.data.dof.keyframe_insert('aperture_fstop', frame=T(t))


def shot(set_, t0, t1, p0, p1, l0, l1, lens0=35, lens1=None, fs=4.0, roll0=0, roll1=None, env=None):
    w = lambda p: tuple(Vector(p) + Vector(OFF[set_]))
    C.shot(T(t0), T(t1), w(p0), w(p1), w(l0), w(l1), lens0, lens1, roll0, roll1)
    stop(t0, fs)
    if env:
        A.show(T(t0), env)


ENV = dict(hook=['porch', 'c_hook'], street=['porch', 'c_street'], rule1=['porch', 'c_rule1'], bday=['porch', 'c_bday'],
           shop=['shop', 'c_shop'], bed=['bed', 'c_bed'], kit=['kit', 'c_kit'], y2=['yard2', 'c_y2'])

# 1 HOOK (L01): flash on the porch, push up to his face
look(0, 'dusk'); hz.key_energy(porch_bulb, 1, 90); hz.key_energy(sl, 1, 900)
shot('porch', 0, S['L02'], (1.8, 2.55, 1.45), (1.05, 3.55, 1.95), (0.3, 5.15, 1.6), (0.36, 5.4, 2.6), 32, 30, 2.8, -3, 2, ENV['hook'])
fl(0.0, 2200, 0.35)
# 2 (L02) the wall of town photos, then the school photo on the light box
look(S['L02'], 'inside')
shot('shop', S['L02'], S['L02'] + 2.2, (-2.2, 3.7, 1.55), (-0.5, 3.75, 1.6), (-2.0, 4.9, 1.55), (-0.3, 4.9, 1.75), 30, 32, 5.6, 0, 0, ENV['shop'])
shot('shop', S['L02'] + 2.2, S['L03'], (0.33, 3.85, 1.42), (0.52, 4.45, 1.44), (0.33, 4.9, 1.42), (0.53, 4.9, 1.44), 34, 40, 4.0)
# 3 (L03) the Guest alone under the streetlight, low angle
look(S['L03'], 'dusk')
shot('porch', S['L03'], S['L04'], (-2.6, -6.2, 0.35), (-3.2, -5.2, 0.45), (-4.3, -2.3, 2.0), (-4.35, -2.35, 2.35), 28, 34, 4.0, 2, 0, ENV['street'])
# 4 (L04) the rules board
look(S['L04'], 'inside')
shot('shop', S['L04'], S['L05'], (-1.7, 2.6, 1.6), (-2.05, 2.95, 1.66), (-2.9, 3.45, 1.65), (-2.9, 3.45, 1.68), 30, 34, 4.0, 3, 0, ENV['shop'])
# 5 (L05) rule 1 in town: the streetlights come on, a neighbour lowers her camera
look(S['L05'], 'dusk'); hz.key_energy(sl, T(S['L05']), 0); hz.key_energy(sl, T(S['L05'] + 0.7), 900)
shot('porch', S['L05'], S['L06'], (-1.05, 2.5, 1.3), (-1.3, 2.25, 1.35), (-2.7, 0.6, 1.45), (-2.75, 0.55, 1.5), 32, 36, 3.2, 0, 0, ENV['rule1'])
# 6 (L06) rule 2: she lies awake; he is in the corner by the window
look(S['L06'], 'night'); hz.key_energy(BD['lamp'], 1, 0); hz._bsdf(BD['shade']).inputs['Emission Strength'].default_value = 0
shot('bed', S['L06'], S['L07'], (1.6, 0.6, 1.95), (1.4, 0.8, 1.85), (-0.6, 3.3, 1.0), (-0.6, 3.4, 1.15), 22, 24, 5.6, 0, 0, ENV['bed'])
# 7 (L07) rule 3: his fingers by her shoulder (callback to the hook)
look(S['L07'], 'dusk')
shot('porch', S['L07'], S['L08'], (0.95, 3.85, 1.5), (0.8, 4.0, 1.66), (0.47, 5.1, 1.48), (0.25, 5.1, 1.72), 50, 45, 2.2, 4, 1, ENV['hook'])
# 8 (L08) Pell checks a print, then burns it
look(S['L08'], 'inside')
shot('shop', S['L08'], S['L08'] + 3.3, (0.55, 1.05, 1.2), (0.35, 1.3, 1.25), (-0.55, 2.5, 1.62), (-0.55, 2.55, 1.66), 32, 36, 3.5, 0, 0, ENV['shop'])
shot('shop', S['L08'] + 3.3, S['L09'], (1.85, 0.95, 1.3), (1.75, 1.1, 1.25), (1.0, 2.5, 1.65), (1.0, 2.55, 1.72), 32, 34, 2.8, -4, -2)
# 9 (L09) every birthday: over Mom's shoulder
look(S['L09'], 'gold'); hz.key_energy(sl, T(S['L09']), 0); hz.key_energy(porch_bulb, T(S['L09']), 0)
shot('porch', S['L09'], S['L10'], (0.85, -0.65, 1.75), (0.7, -0.3, 1.75), (0.0, 4.4, 1.0), (0.0, 4.4, 1.05), 42, 46, 4.0, 0, 0, ENV['bday'])
fl(S['L10'] - 0.4, 1500, 0.25)
# 10-13 (L10-L13) the album: 8, 9, 10, 11
look(S['L10'], 'morning')
shot('kit', S['L10'], S['L11'], (-0.77, 1.73, 1.12), (-0.77, 1.75, 1.0), (-0.77, 1.75, 0.81), (-0.77, 1.755, 0.81), 35, 35, 2.8, 4, -4, ENV['kit'])
shot('kit', S['L11'], S['L12'], (-0.95, 1.5, 0.98), (-0.9, 1.52, 0.95), (-0.77, 1.57, 0.81), (-0.77, 1.57, 0.81), 40, 42, 2.8, -6, -3)
shot('kit', S['L12'], S['L13'], (-0.47, 1.62, 1.02), (-0.47, 1.68, 0.93), (-0.47, 1.75, 0.81), (-0.47, 1.75, 0.81), 38, 44, 2.8, 0, 2)
shot('kit', S['L13'], S['L14'], (-0.4, 1.47, 0.97), (-0.46, 1.54, 0.88), (-0.47, 1.57, 0.81), (-0.5, 1.575, 0.81), 38, 50, 2.0, 5, 9)
# 14 (L14) twelve candles
shot('kit', S['L14'], S['L15'], (0.1, 1.05, 0.95), (0.05, 1.2, 0.98), (-0.05, 1.8, 1.05), (-0.05, 2.0, 1.25), 32, 36, 2.4, 0, 0)
# 15 (L15) mom doesn't want to; dad steps in
look(S['L15'], 'gold')
shot('porch', S['L15'], S['L15'] + 1.95, (-0.6, 2.9, 1.2), (-0.5, 2.7, 1.25), (0.3, 1.0, 1.55), (0.35, 1.0, 1.6), 38, 40, 3.2, 0, 0, ENV['bday'])
shot('porch', S['L15'] + 1.95, S['L16'], (1.9, 3.3, 1.5), (1.75, 3.1, 1.5), (0.6, 1.0, 1.55), (0.6, 1.1, 1.55), 34, 38, 3.2, 2, 0)
# 16 (L16) the flash: he isn't in it
shot('porch', S['L16'], S['L16'] + 1.65, (-0.4, 1.0, 1.5), (-0.32, 1.5, 1.5), (0.0, 4.4, 1.15), (0.0, 4.4, 1.1), 30, 34, 4.5, 0, 0)
fl(S['L16'] + 1.15, 2500, 0.3)
heldC = A.print_card('heldC', PH('bd12'), (0, 0, 0), 0.14, border=0.008)
heldC.location = (0.3, 1.72, 1.48); heldC.rotation_euler = (R(80), 0, R(2))
vis_tree(heldC, [(S['L16'] + 1.65, S['L17'])])
shot('porch', S['L16'] + 1.65, S['L17'], (0.3, 1.45, 1.5), (0.3, 1.5, 1.49), (0.3, 1.75, 1.49), (0.3, 1.75, 1.485), 40, 42, 1.6, 0, 0)
# 17 (L17) she shows Pell; he doesn't smile
look(S['L17'], 'inside')
shot('shop', S['L17'], S['L18'], (1.7, 1.0, 1.45), (1.55, 1.15, 1.45), (-0.35, 1.8, 1.3), (-0.35, 1.85, 1.4), 28, 32, 4.0, 0, 0, ENV['shop'])
# 18 (L18) Pell: 'then where is he?'
shot('shop', S['L18'], S['L19'], (0.05, 0.5, 1.62), (-0.1, 0.95, 1.66), (-0.4, 2.7, 1.68), (-0.4, 2.65, 1.62), 40, 50, 2.4, -2, 2)
# 19 (L19) 1987
shot('shop', S['L19'], S['L19'] + 2.0, (0.25, 1.25, 1.85), (0.1, 1.45, 1.78), (-0.65, 2.1, 1.08), (-0.62, 2.05, 1.08), 34, 38, 4.0, 0, 0)
shot('shop', S['L19'] + 2.0, S['L20'], (-0.62, 1.96, 1.42), (-0.62, 2.0, 1.25), (-0.62, 2.0, 1.077), (-0.625, 2.005, 1.077), 40, 40, 2.4, 0, 3)
# 20 (L20) the daughter in the blue hoodie ... then her face
shot('shop', S['L20'], S['L20'] + 1.6, (-0.615, 2.0, 1.2), (-0.618, 2.0, 1.14), (-0.62, 2.002, 1.077), (-0.618, 2.004, 1.077), 40, 50, 1.6, 3, 6)
shot('shop', S['L20'] + 1.6, S['L21'], (-0.4, 2.2, 1.25), (-0.42, 2.05, 1.22), (-0.5, 1.3, 1.25), (-0.5, 1.3, 1.25), 45, 55, 2.0, -3, -5)
# 21 (L21) that night; the click; a flash from the corner
look(S['L21'], 'night')
shot('bed', S['L21'], S['L22'], (0.35, 1.35, 1.75), (-0.05, 1.75, 1.6), (-1.25, 3.05, 0.86), (-1.35, 3.05, 0.86), 30, 36, 4.0, 0, 0, ENV['bed'])
# 22 (L22) something slides under the door (floor level)
shot('bed', S['L22'], S['L23'], (1.0, 0.7, 0.12), (1.12, 0.76, 0.1), (1.9, 1.0, 0.04), (1.8, 1.0, 0.03), 24, 28, 2.8)
# 23 (L23) the polaroid over her shoulder, then her face
shot('bed', S['L23'], S['L23'] + 1.95, (-1.5, 2.66, 1.52), (-1.42, 2.7, 1.47), (-0.86, 2.86, 1.02), (-0.86, 2.86, 1.02), 42, 50, 2.8)
shot('bed', S['L23'] + 1.95, S['L24'], (-0.15, 2.85, 1.28), (-0.3, 2.9, 1.27), (-1.3, 3.1, 1.32), (-1.3, 3.1, 1.32), 40, 46, 2.8)
# 24 (L24) rule two: close on her, he is behind her out of focus (deliberate shallow DOF)
shot('bed', S['L24'], S['L25'], (0.0, 2.45, 1.42), (-0.12, 2.52, 1.4), (-1.27, 3.2, 1.38), (-1.28, 3.22, 1.38), 32, 36, -1.8)
# 25 (L25) so I didn't look: high, from the front
shot('bed', S['L25'], S['L26'], (0.9, 2.55, 1.95), (0.8, 2.62, 1.9), (-1.35, 3.5, 1.3), (-1.35, 3.5, 1.3), 24, 26, 4.0)
# 26 (L26) morning: she walks to the fridge
look(S['L26'], 'morning')
shot('kit', S['L26'], S['L27'], (-2.0, 0.15, 1.4), (-1.5, 0.4, 1.45), (-0.6, 1.0, 1.0), (1.0, 2.4, 1.2), 24, 28, 4.0, 0, 0, ENV['kit'])
# 27 (L27) the new photo  28 (L28) she had no face (snap zoom)
shot('kit', S['L27'], S['L28'], (1.72, 2.6, 1.42), (1.72, 2.85, 1.44), (1.72, 3.29, 1.43), (1.72, 3.29, 1.44), 35, 38, 2.4, 0, 0)
shot('kit', S['L28'], S['L28'] + 0.25, (-1.95, 0.8, 1.57), (-2.1, 0.8, 1.58), (-2.48, 0.8, 1.57), (-2.48, 0.8, 1.58), 40, 50, 4.0, 0, 2)
C.at(T(S['L29']) - 1, Vector((-2.12, 0.8, 1.58)) + Vector(OFF['kit']), Vector((-2.48, 0.8, 1.58)) + Vector(OFF['kit']), 52)
# 29 (L29) mom: 'isn't it perfect?'
shot('kit', S['L29'], S['L30'], (1.25, 1.2, 1.45), (1.45, 1.45, 1.5), (2.3, 2.6, 1.6), (2.3, 2.6, 1.62), 40, 44, 2.6, 0, 0)
# 30 (L30) she screams; mom walks past her
shot('kit', S['L30'], S['L30'] + 1.5, (1.95, 2.0, 1.3), (1.8, 2.05, 1.28), (1.15, 2.15, 1.25), (1.15, 2.15, 1.25), 40, 55, 2.0, 3, 6)
shot('kit', S['L30'] + 1.5, S['L31'], (-0.6, 0.4, 1.3), (-0.4, 0.5, 1.3), (1.4, 2.2, 1.1), (1.0, 1.6, 1.1), 28, 28, 4.0, 0, 0)
# 31 (L31) another family's photo ... 32 (L32) the girl at the back is her
look(S['L31'], 'day')
shot('yard2', S['L31'], S['L32'], (0.55, -2.6, 1.45), (0.0, -1.4, 1.5), (0.0, 4.4, 1.4), (-2.6, 6.2, 1.3), 30, 36, 5.6, 0, 0, ENV['y2'])
shot('yard2', S['L32'], END, (-3.7, 1.4, 1.3), (-4.0, 2.4, 1.28), (-6.8, 9.0, 1.15), (-6.8, 9.0, 1.2), 60, 85, 3.0, 0, 0)
fl(E['L32'] + 0.45, 6000, 0.6)
A.finish_show()
hz._const(sun.data.animation_data); hz._const(sc.world.node_tree.animation_data)
for fc in hz._fcurves(C.o.data.animation_data.action):
    if 'fstop' in fc.data_path:
        for k in fc.keyframe_points:
            k.interpolation = 'CONSTANT'
print('BUILD %.1fs, %d objects' % (time.time() - T0, len(D.objects)), flush=True)
hz.run(o, T(END))
print('DONE %.1fs' % (time.time() - T0), flush=True)
