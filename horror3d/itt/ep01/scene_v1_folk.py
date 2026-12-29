"""IN THIS TOWN - EP01 'THE GUEST' (Ashwood). 1080x1920, 30 fps, ~97 s, timed to vo/timing.json.
Render: python scene.py -- --start 1 --end 2911 --out frames        stills: -- --stills 0.5,5,10 --pct 25
Every shot below is keyed to a VO line start (S['L09'] etc.)."""
import sys, os, math, json, time
T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
import bpy, hz, folk, ashwood as A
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

sc = hz.new_scene(spp=24, look='AgX - Punchy', exposure=0.0)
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
    'dusk':  ((0.35, 0.38, 0.75), 0.45, 0.35, (1, 0.45, 0.25), (R(84), 0, R(-60))),
    'night': ((0.1, 0.13, 0.3), 0.08, 0.0, (0.5, 0.6, 1), (R(60), 0, 0)),
    'inside': ((0.6, 0.65, 0.8), 0.15, 0.0, (1, 1, 1), (R(60), 0, 0)),
    'morning': ((1, 0.95, 0.9), 0.35, 0.0, (1, 1, 1), (R(60), 0, 0)),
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
with A.Set('kit', OFF['kit']):
    KT = A.kitchen('k')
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

# ------------------------------------------------------------------ CASTS
print('T', round(time.time() - T0, 1), '---- CASTS', flush=True)
with A.Set('c_hook', OFF['porch']):        # hook pose (also the L07 callback)
    kidH = folk.Folk('kidH', 'kid', (0.2, 5.05, 0.5), 0)
    booH = hz.ghost_mascot('booH', (0.2, 4.76, 1.03), 0.3, glow=0.05)
    kidH.reach(0, 'L', (0.08, 4.78, 1.12), bend=60); kidH.reach(0, 'R', (0.32, 4.78, 1.12), bend=60)
    kidH.face(0, 'smile'); kidH.blink(1.6, 'smile')
    gH = folk.guest('gH', (0.32, 5.45, 0.5), 0)
    gH.pose(0, neck=(18, 0, 6), pelvis=(6, 0, 0))
    gH.reach(0, 'R', (0.5, 5.1, 1.5), bend=30, wrist=(-60, 0, 0))
    gH.pose(2.2, neck=(18, 0, 6)); gH.pose(3.2, neck=(26, 0, -14))         # the head tilts as we reach his face
    gH.pose(S['L07'], neck=(18, 0, 6)); gH.pose(S['L07'] + 1.6, neck=(30, 0, 18))
    kidH.face(S['L07'], 'smile'); kidH.blink(S['L07'] + 1.2, 'smile')
with A.Set('c_street', OFF['porch']):      # the Guest alone under the streetlight
    gS = folk.guest('gS', (-4.35, -2.35, 0), R(-10))
    gS.pose(0, neck=(4, 0, 0))
    hz.key(gS.neck, 'rotation_euler', T(S['L03'] + 1.6), Vector((R(4), 0, 0)))
    hz.key(gS.neck, 'rotation_euler', T(S['L03'] + 2.5), Vector((R(12), R(6), R(28))))    # turns his face to us on 'the Guest'
with A.Set('c_rule1', OFF['porch']):       # a neighbour lowers her camera when the streetlights come on
    momR = folk.Folk('momR', 'mom', (-2.6, 0.9, 0), R(160), top=(0.45, 0.25, 0.1))
    camR = folk.rbox('camR', (0.14, 0.08, 0.09), hz.mat('camRm', (0.04, 0.04, 0.04), 0.3), 0.3)
    folk.put(camR, momR.hand['R'], (0.04, -0.04, -0.12))
    t0 = S['L05']
    momR.face(t0, 'neutral')
    momR.reach(t0, 'R', (-2.48, 0.55, 1.55), bend=50); momR.reach(t0, 'L', (-2.72, 0.55, 1.5), bend=50)
    momR.pose(t0, neck=(10, 0, 0))
    momR.reach(t0 + 0.75, 'R', (-2.48, 0.55, 1.55), bend=50); momR.reach(t0 + 0.75, 'L', (-2.72, 0.55, 1.5), bend=50)
    momR.reach(t0 + 1.15, 'R', (-2.42, 0.7, 0.95), bend=40); momR.reach(t0 + 1.15, 'L', (-2.85, 0.75, 0.9), bend=30)
    momR.face(t0 + 0.8, 'worried'); momR.pose(t0 + 1.0, neck=(-6, 0, 30)); momR.face(t0 + 1.3, 'scared')
with A.Set('c_bday', OFF['porch']):        # her 12th birthday
    kidB = folk.Folk('kidB', 'kid', (0.0, 4.48, 0.25), 0)
    booB = hz.ghost_mascot('booB', (0.0, 4.2, 1.08), 0.3)
    kidB.reach(0, 'L', (-0.12, 4.2, 1.2), bend=60); kidB.reach(0, 'R', (0.12, 4.2, 1.2), bend=60)
    momB = folk.Folk('momB', 'mom', (0.25, 0.9, 0), R(180))
    camB = folk.rbox('camB', (0.15, 0.09, 0.1), hz.mat('camBm', (0.04, 0.04, 0.04), 0.3), 0.3)
    lensB = hz.cyl('lensB', (0, 0, 0), 0.03, 0.05, hz.mat('lensm', (0.6, 0.6, 0.62), 0.2, metal=1), 16, rot=(R(90), 0, 0))
    folk.put(camB, momB.hand['R'], (0.05, -0.04, -0.12)); folk.put(lensB, camB, (0, -0.06, 0))
    dadB = folk.Folk('dadB', 'dad', (1.1, 0.7, 0), R(200))
    t0 = S['L09']
    kidB.face(t0, 'smile'); kidB.blink(t0 + 2.0, 'smile')
    for t in (t0, t0 + 1.2):
        momB.reach(t, 'R', (0.38, 1.25, 1.62), bend=50); momB.reach(t, 'L', (0.12, 1.25, 1.58), bend=50)
    momB.pose(t0, neck=(4, 0, 0)); momB.face(t0, 'smile')
    dadB.face(t0, 'smile')
    # L15 mom hesitates, dad steps in
    t1 = S['L15']
    momB.reach(t1, 'R', (0.42, 1.05, 1.0), bend=40); momB.reach(t1, 'L', (0.08, 1.05, 0.95), bend=40)
    momB.face(t1, 'worried')
    for i, yaw in enumerate((-14, 14, -12, 10, 0)):
        momB.pose(t1 + 0.4 + i * 0.3, neck=(-4, 0, yaw))
    dadB.face(t1, 'neutral')
    dadB.walk(t1 + 0.2, t1 + 1.4, (1.1, 0.7, 0), (0.85, 1.22, 0))
    dadB.place(t1 + 1.4, (0.85, 1.22, 0), None, 'CONSTANT')
    dadB.place(t1 + 1.6, None, R(230), 'CONSTANT')
    dadB.reach(t1 + 1.5, 'R', (0.75, 1.3, 1.6), bend=40)
    dadB.reach(t1 + 2.1, 'R', (0.5, 1.05, 1.62), bend=40)       # hand on her shoulder
    dadB.face(t1 + 2.0, 'sad')
    dadB.pose(t1 + 2.2, neck=(8, 0, 24))
    momB.face(t1 + 3.2, 'sad')
    # L16 the photo without him
    t2 = S['L16']
    momB.place(t2, (0.25, 0.9, 0), R(180))
    for t in (t2, t2 + 1.1):
        momB.reach(t, 'R', (0.38, 1.25, 1.62), bend=50); momB.reach(t, 'L', (0.12, 1.25, 1.58), bend=50)
    momB.face(t2, 'worried')
    dadB.place(t2, (1.6, 1.1, 0), R(195)); dadB.face(t2, 'worried')
    kidB.face(t2, 'worried'); kidB.face(t2 + 1.5, 'smile')
with A.Set('c_shop', OFF['shop']):
    pell = folk.Folk('pell', 'pell', (-0.6, 2.7, 0), 0)
    kidS = folk.Folk('kidS', 'kid', (-0.35, 1.2, 0), R(180))
    loupe = hz.cyl('loupe', (0, 0, 0), 0.025, 0.045, hz.mat('loupem', (0.08, 0.08, 0.08), 0.3), 16)
    folk.put(loupe, pell.hand['R'], (0, -0.02, -0.1), (R(90), 0, 0))
    burn = A.print_card('burnph', PH('bd9'), (0, 0, 0), 0.12, border=0.006)
    old = A.print_card('oldph', PH('y1987'), (-0.62, 2.0, 1.077), 0.15, rot=(0, 0, R(4)), border=0.01)
    held = A.print_card('heldph', PH('bd12'), (-0.25, 1.75, 1.047), 0.13, rot=(0, 0, R(176)), border=0.007)
    # L08: Pell checks a print with the loupe, then burns it
    t0 = S['L08']
    kidS.place(0, (-0.35, -3.0, 0), R(180))
    pell.face(t0, 'suspicious')
    pell.pose(t0, neck=(24, 0, 0), pelvis=(14, 0, 0))
    pell.reach(t0, 'R', (-0.52, 2.2, 1.42), bend=60, wrist=(60, 0, 0))
    pell.reach(t0, 'L', (-0.72, 2.25, 1.15), bend=60)
    pell.blink(t0 + 1.4, 'suspicious'); pell.face(t0 + 2.3, 'angry')
    burn.parent = pell.hand['L']; burn.location = (0, -0.03, -0.1); burn.rotation_euler = (R(-90), 0, 0)
    tb = S['L08'] + 3.3
    pell.pose(tb, neck=(20, 0, 0), pelvis=(10, 0, 0))
    pell.place(t0, (-0.6, 2.7, 0), 0)
    pell.place(tb, (0.9, 2.65, 0), R(10))
    pell.reach(tb, 'L', (1.12, 2.08, 1.62), bend=50, interp='CONSTANT')
    pell.reach(tb + 1.0, 'L', (1.18, 2.02, 1.4), bend=50)
    pell.reach(tb + 1.8, 'L', (1.2, 2.0, 1.29), bend=50)
    for f_ in SH['flames']:
        hz.key_hide(f_, 1, True); hz.key_hide(f_, T(tb + 1.6), False); hz.key_hide(f_, T(E['L08'] + 0.6), True)
    vis_tree(burn, [(S['L08'], tb + 2.0)])
    pell.face(tb, 'angry'); pell.face(tb + 1.9, 'sad')
    fire = SH['fire']
    hz.key_energy(fire, 1, 0)
    hz.key_energy(fire, T(tb + 1.6), 0)
    for i in range(int((E['L08'] + 0.6 - tb - 1.6) * 15)):        # flicker (deterministic)
        t = tb + 1.6 + i / 15
        hz.key_energy(fire, T(t), 9 + 7 * math.sin(i * 1.7) + 5 * math.sin(i * 3.1 + 1), 'LINEAR')
    hz.key_energy(fire, T(E['L08'] + 0.7), 0)
    hz.key_emit(SH['coals'], T(tb + 1.6), 0); hz.key_emit(SH['coals'], T(tb + 1.7), 6); hz.key_emit(SH['coals'], T(E['L08'] + 0.7), 0)
    # L17-L20: the girl brings the photo; Pell answers
    t3 = S['L17']
    pell.place(t3, (-0.4, 2.7, 0), 0)
    kidS.place(t3, (-0.3, 1.25, 0), R(180))
    kidS.face(t3, 'happy'); pell.face(t3, 'neutral')
    kidS.reach(t3, 'R', (-0.25, 1.6, 1.08), bend=40); kidS.reach(t3 + 0.7, 'R', (-0.28, 1.78, 1.07), bend=40)
    kidS.reach(t3 + 1.3, 'R', (-0.18, 1.45, 0.75), bend=20)
    pell.pose(t3, neck=(22, 0, 0), pelvis=(8, 0, 0))
    pell.reach(t3, 'R', (-0.2, 2.25, 1.07), bend=30); pell.reach(t3, 'L', (-0.6, 2.25, 1.07), bend=30)
    pell.face(t3 + 1.6, 'worried')
    pell.pose(t3 + 1.8, neck=(4, 0, 0), pelvis=(0, 0, 0))
    kidS.face(t3 + 1.9, 'worried')
    t4 = S['L18']
    pell.talk(t4, E['L18'], rest='worried')
    pell.pose(t4, neck=(2, 0, 0), pelvis=(0, 0, 0))
    pell.pose(E['L18'] - 1.6, neck=(-8, 0, 0), pelvis=(18, 0, 0))      # leans in: 'then where is he?'
    pell.face(E['L18'], 'scared')
    t5 = S['L19']
    pell.pose(t5, neck=(26, 0, 0), pelvis=(10, 0, 0))
    pell.reach(t5, 'L', (-0.9, 2.15, 1.12), bend=40)
    pell.reach(t5 + 1.0, 'L', (-0.7, 2.05, 1.1), bend=40)
    pell.reach(t5 + 1.8, 'L', (-0.85, 2.3, 1.2), bend=40)
    vis_tree(old, [(t5 + 0.95, S['L21'])])
    pell.face(t5, 'sad')
    kidS.place(t5, (-0.5, 1.3, 0), R(180))
    kidS.face(S['L20'], 'worried'); kidS.face(S['L20'] + 1.3, 'shock'); kidS.blink(S['L20'] + 2.4, 'scared')
    kidS.pose(S['L20'] + 1.3, neck=(16, 0, 0))
    kidS.reach(S['L20'], 'R', (-0.45, 1.65, 1.08), bend=40); kidS.reach(S['L20'], 'L', (-0.62, 1.65, 1.08), bend=40)
with A.Set('c_bed', OFF['bed']):
    kidN = folk.Folk('kidN', 'kid', (-0.15, 3.1, 0.74), 0)
    kidN.root.rotation_euler = (R(-90), 0, R(90))
    hz.key(kidN.root, 'rotation_euler', 1, Vector((R(-90), 0, R(90))), 'CONSTANT')
    kidN.place(0, (-0.15, 3.1, 0.74))
    booN = hz.ghost_mascot('booN', (-1.45, 2.78, 0.72), 0.26, rot_z=R(-60))
    gN = folk.guest('gN', (0.05, 4.2, 0), R(-44))
    gN.place(S['L06'], (0.05, 4.2, 0), R(-44)); gN.place(S['L24'], (-1.95, 3.72, 0), R(50))
    gN.pose(0, neck=(34, 0, 10), pelvis=(10, 0, 0))
    pol = A.print_card('pol', PH('sleep'), (1.62, 1.0, 0.003), 0.08, aspect=1.0, border=0.008, bottom=0.026, rot=(0, 0, R(95)), paper=(0.95, 0.95, 0.93))
    hall_feet = [hz.cube('foot%d' % i, (2.32, 0.88 + i * 0.24, 0.035), (0.3, 0.11, 0.07), hz.mat('footm', (0.01, 0.01, 0.01), 0.3)) for i in range(2)]
    # L06: lying awake, the Guest in the corner (unseen by her)
    t0 = S['L06']
    kidN.face(t0, 'worried'); kidN.blink(t0 + 0.9, 'worried')
    kidN.pose(t0, neck=(0, 0, 0))
    # L21-L25
    t1 = S['L21']
    kidN.face(t1, 'neutral'); kidN.face(t1 + 0.7, 'worried')
    kidN.pose(t1 + 0.4, neck=(0, 0, 0)); kidN.pose(t1 + 0.9, neck=(0, 0, 25))
    tf = S['L22'] - 0.75
    kidN.face(tf, 'shock')
    pf = hz.light('AREA', 'cornerflash', (1.75, 4.3, 2.35), 0, (1, 1, 1), 0.15, rot=(R(45), 0, R(135)))
    hz.key_energy(pf, 1, 0); hz.key_energy(pf, T(tf), 900); hz.key_energy(pf, T(tf) + 2, 200); hz.key_energy(pf, T(tf) + 4, 0)
    hz.key_energy(BD['hall'], 1, 0); hz.key_energy(BD['hall'], T(S['L22'] - 0.1), 120)
    hz.key_energy(BD['hall'], T(S['L24']), 0)
    for f_ in hall_feet:
        hz.key_hide(f_, 1, True); hz.key_hide(f_, T(S['L22']), False); hz.key_hide(f_, T(S['L22'] + 1.5), True)
    hz.key(pol, 'location', T(S['L22'] + 0.3), Vector((2.12, 1.0, 0.003)), 'BEZIER')
    hz.key(pol, 'location', T(S['L22'] + 1.3), Vector((1.62, 1.0, 0.003)), 'BEZIER')
    vis_tree(pol, [(S['L22'], S['L23'])])
    # L23 sitting up holding the polaroid (a second polaroid in her hand)
    t2 = S['L23']
    kidN.place(t2, (-1.35, 3.1, 0.05))
    hz.key(kidN.root, 'rotation_euler', T(t2), Vector((0, 0, R(90))), 'CONSTANT')
    kidN.pose(t2, hipL=(-90, 0, 0), hipR=(-90, 0, 0), kneeL=(0, 0, 0), kneeR=(0, 0, 0), neck=(22, 0, 0), interp='CONSTANT')
    kidN.reach(t2, 'L', (-0.97, 3.04, 0.98), bend=50, interp='CONSTANT'); kidN.reach(t2, 'R', (-0.97, 3.18, 0.98), bend=50, interp='CONSTANT')
    kidN.face(t2, 'scared'); kidN.blink(t2 + 1.4, 'scared')
    pol2 = A.print_card('pol2', PH('sleep'), (-0.93, 3.11, 1.0), 0.08, aspect=1.0, border=0.008, bottom=0.026, rot=(R(90), 0, R(90)), paper=(0.95, 0.95, 0.93))
    vis_tree(pol2, [(t2, S['L24'])])
    hz.key(booN, 'location', 1, Vector((-1.45, 2.78, 0.72)), 'CONSTANT')
    hz.key(booN, 'location', T(t2), Vector((-1.6, 2.6, 0.62)), 'CONSTANT')
    hz.key(booN, 'rotation_euler', 1, Vector((0, 0, R(-60))), 'CONSTANT')
    # L24: CU, the Guest out of focus behind her by the window
    t3 = S['L24']
    kidN.reach(t3, 'L', (-1.2, 3.0, 0.75), bend=30); kidN.reach(t3, 'R', (-1.2, 3.2, 0.75), bend=30)
    kidN.pose(t3, neck=(4, 0, 0))
    kidN.face(t3, 'terrified')
    for i in range(10):
        kidN.pose(t3 + 0.2 + i * 0.22, neck=(4 + (i % 2) * 1.5, 0, (-1) ** i * 1.2))
    for f_ in [gN.root]:
        pass
    # L25: eyes shut, she curls down and hugs Boo; seen from the corner
    t4 = S['L25']
    kidN.face(t4, 'blink'); kidN.face(t4 + 1.4, 'scared'); kidN.face(t4 + 1.55, 'blink')
    kidN.pose(t4, neck=(30, 0, 0))
    kidN.reach(t4, 'L', (-1.05, 3.0, 0.95), bend=80); kidN.reach(t4, 'R', (-1.05, 3.2, 0.95), bend=80)
    hz.key(booN, 'location', T(t4), Vector((-0.92, 3.1, 0.92)), 'CONSTANT')
    hz.key(booN, 'rotation_euler', T(t4), Vector((0, 0, R(-90))), 'CONSTANT')
    # gN is visible in L06 and L24 only
    vis_tree(gN.root, [(S['L06'], S['L07']), (S['L24'], S['L25'])])
with A.Set('c_kit', OFF['kit']):
    kidK = folk.Folk('kidK', 'kid', (-0.05, 2.25, 0), 0)
    momK = folk.Folk('momK', 'mom', (2.35, 2.55, 0), R(-35))
    momK.place(0, (5.0, 0.5, 0), R(-35))
    kidK.place(0, (-0.05, 2.25, 0), 0)
    t0 = S['L14']
    kidK.face(t0, 'happy'); kidK.pose(t0, pelvis=(0, 0, 0), neck=(0, 0, 0))
    kidK.pose(t0 + 0.8, pelvis=(22, 0, 0), neck=(8, 0, 0)); kidK.face(t0 + 0.8, 'talk_o')
    kidK.face(t0 + 1.5, 'happy')
    for fl in flames:
        hz.key_hide(fl, 1, False); hz.key_hide(fl, T(t0 + 1.1), True)
    hz.key_energy(KT['candle'], 1, 6); hz.key_energy(KT['candle'], T(t0 + 1.1), 0)
    # L26 she walks in toward the fridge
    t1 = S['L26']
    kidK.walk(t1, t1 + 2.4, (-2.2, 1.0, 0), (1.0, 2.55, 0))
    kidK.pose(t1, pelvis=(0, 0, 0), neck=(0, 0, 0))
    kidK.face(t1, 'neutral'); kidK.face(t1 + 2.0, 'worried')
    kidK.place(t1 + 2.4, (1.0, 2.55, 0), None, 'CONSTANT')
    kidK.place(t1 + 2.45, None, R(200), 'BEZIER')
    kidK.pose(t1 + 2.5, neck=(-4, 0, 0))
    # L29/L30: mom by the fridge, happy; the girl screams; mom looks through her
    t2 = S['L29']
    momK.place(t2, (2.35, 2.55, 0), R(-35))
    momK.face(t2, 'happy'); momK.talk(t2 + 0.1, E['L29'], rest='happy')
    momK.reach(t2, 'L', (1.85, 3.0, 1.2), bend=30)
    kidK.place(t2, (1.15, 2.15, 0), R(108)); kidK.face(t2, 'shock')
    t3 = S['L30']
    kidK.face(t3, 'terrified'); kidK.pose(t3, neck=(-14, 0, 0), pelvis=(-4, 0, 0))
    kidK.reach(t3 + 0.1, 'L', (1.0, 2.0, 1.55), bend=50); kidK.reach(t3 + 0.1, 'R', (1.35, 2.0, 1.55), bend=50)
    momK.face(t3, 'happy')
    momK.walk(t3 + 1.6, t3 + 3.2, (2.35, 2.55, 0), (0.6, 0.3, 0), step=0.4)
    momK.face(t3 + 1.6, 'smile')
with A.Set('c_y2', OFF['yard2']):          # another family's photo, years later
    fam = [folk.Folk('fa', 'dad', (0.75, 4.55, 0.25), R(-6), top=(0.2, 0.3, 0.45), beard=None, hair=('short', (0.3, 0.2, 0.1))),
           folk.Folk('fm', 'mom', (-0.7, 4.55, 0.25), R(6), top=(0.6, 0.15, 0.3)),
           folk.Folk('fk', 'kid', (0.05, 4.25, 0.25), 0, top=(0.9, 0.55, 0.1), hair=('tuft', (0.1, 0.06, 0.03)))]
    fam[2].root.scale = (0.85, 0.85, 0.85)
    for f_ in fam:
        f_.face(0, 'smile'); f_.blink(S['L31'] + 1.0, 'smile')
    fam[0].reach(0, 'L', (0.35, 4.3, 1.45), bend=40); fam[1].reach(0, 'R', (-0.3, 4.3, 1.4), bend=40)
    tri = hz.mat('tripod', (0.05, 0.05, 0.05), 0.4)
    for i in range(3):
        a = R(i * 120)
        hz.cyl('trl%d' % i, (0.3 + math.cos(a) * 0.15, -2.0 + math.sin(a) * 0.15, 0.62), 0.012, 1.3, tri, 6, rot=(math.sin(a) * 0.23, -math.cos(a) * 0.23, 0))
    hz.cube('tricam', (0.3, -2.0, 1.33), (0.16, 0.1, 0.11), tri, bevel=0.01)
    hz.cyl('trilens', (0.3, -1.93, 1.33), 0.035, 0.06, hz.mat('trl', (0.5, 0.5, 0.52), 0.2, metal=1), 16, rot=(R(90), 0, 0))
    girl = folk.Folk('kidY', 'kid', (-6.8, 9.0, 0), R(25))
    booY = hz.ghost_mascot('booY', (-6.68, 8.75, 0.88), 0.3)
    girl.reach(0, 'L', (-6.8, 8.73, 1.0), bend=60); girl.reach(0, 'R', (-6.57, 8.83, 1.0), bend=60)
    girl.face(0, 'sad'); girl.blink(S['L32'] + 0.4, 'sad')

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
look(0, 'dusk'); hz.key_energy(porch_bulb, 1, 45); hz.key_energy(sl, 1, 900)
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
shot('bed', S['L06'], S['L07'], (1.0, 1.0, 1.9), (0.75, 1.3, 1.8), (-0.75, 3.4, 1.0), (-0.8, 3.7, 1.35), 22, 24, 5.6, 0, 0, ENV['bed'])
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
shot('shop', S['L19'], S['L19'] + 2.0, (-0.1, 1.2, 1.9), (-0.25, 1.45, 1.8), (-0.65, 2.1, 1.08), (-0.62, 2.05, 1.08), 34, 38, 4.0, 0, 0)
shot('shop', S['L19'] + 2.0, S['L20'], (-0.62, 1.96, 1.42), (-0.62, 2.0, 1.25), (-0.62, 2.0, 1.077), (-0.625, 2.005, 1.077), 40, 40, 2.4, 0, 3)
# 20 (L20) the daughter in the blue hoodie ... then her face
shot('shop', S['L20'], S['L20'] + 1.6, (-0.615, 2.0, 1.2), (-0.618, 2.0, 1.14), (-0.62, 2.002, 1.077), (-0.618, 2.004, 1.077), 40, 50, 1.6, 3, 6)
shot('shop', S['L20'] + 1.6, S['L21'], (-0.4, 2.2, 1.25), (-0.42, 2.05, 1.22), (-0.5, 1.3, 1.25), (-0.5, 1.3, 1.25), 45, 55, 2.0, -3, -5)
# 21 (L21) that night; the click; a flash from the corner
look(S['L21'], 'night')
shot('bed', S['L21'], S['L22'], (0.5, 0.8, 1.4), (0.3, 1.2, 1.35), (-1.3, 3.1, 0.75), (-1.4, 3.1, 0.75), 30, 34, 4.0, 0, 0, ENV['bed'])
# 22 (L22) something slides under the door
shot('bed', S['L22'], S['L23'], (1.05, 0.62, 0.09), (1.2, 0.68, 0.08), (2.0, 1.0, 0.03), (1.9, 1.0, 0.02), 26, 30, 2.4, 0, 0)
# 23 (L23) the photo of her asleep
shot('bed', S['L23'], S['L23'] + 1.9, (0.3, 2.2, 1.35), (0.15, 2.4, 1.3), (-1.2, 3.1, 1.15), (-1.2, 3.1, 1.12), 34, 38, 3.2, 0, 0)
shot('bed', S['L23'] + 1.9, S['L24'], (-0.6, 3.11, 1.03), (-0.66, 3.11, 1.02), (-0.93, 3.11, 1.0), (-0.93, 3.11, 1.0), 40, 46, 1.6, 2, 5)
# 24 (L24) rule two. Close on her; he is behind her, out of focus
shot('bed', S['L24'], S['L25'], (-0.45, 2.35, 1.32), (-0.62, 2.5, 1.3), (-1.3, 3.08, 1.26), (-1.3, 3.08, 1.26), 45, 55, 1.6, -2, -4)
# 25 (L25) so I didn't look: from the corner where he stood
shot('bed', S['L25'], S['L26'], (1.75, 4.25, 2.35), (1.65, 4.15, 2.3), (-1.1, 3.1, 0.7), (-1.1, 3.1, 0.75), 28, 30, 5.6, 0, 0)
# 26 (L26) morning: she walks to the fridge
look(S['L26'], 'morning')
shot('kit', S['L26'], S['L27'], (-1.0, -0.6, 1.4), (0.3, 0.6, 1.45), (-1.5, 1.5, 1.0), (1.3, 3.0, 1.35), 24, 30, 4.0, 0, 0, ENV['kit'])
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
