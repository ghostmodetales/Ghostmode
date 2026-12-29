"""IN THIS TOWN - R6 look test: EP01 lines L21-L25 ('That night, I heard it' ... 'So I didn't look'), ~12.5 s.
Same VO timing as EP01 (vo/timing.json); demo frame 1 = episode time D0.
Render: python scene.py -- --start 1 --end 375 --out frames     stills: -- --stills 1,3.5,5.5 --pct 25
Photo of her asleep (the polaroid): python scene.py -- --photo assets/ph_sleep_raw.png"""
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
import bpy, hz, r6, ashwood as A
from mathutils import Vector
R = math.radians
D = bpy.data
o = hz.cli()
EP = os.path.join(HERE, '..', 'ep01')
TM = {l['key']: l for l in json.load(open(os.path.join(EP, 'vo', 'timing.json')))['lines']}
D0, D1 = 62.95, 75.45
S = {k: v['start'] - D0 for k, v in TM.items()}
END = hz.T(D1 - D0)
PHOTO = o.get('photo')

sc = hz.new_scene(spp=24, look='AgX - Punchy')
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5; sc.render.motion_blur_position = 'START'
hz.world_color((0.035, 0.04, 0.09), 1.0)

# ---------------------------------------------------------------- set: Lily's bedroom at night (blue-violet + warm practicals)
BD = A.bedroom('b')
hz.key_energy(BD['lamp'], 1, 0)
hz._bsdf(BD['shade']).inputs['Emission Strength'].default_value = 0.0
BD['moon'].data.energy = 420
BD['fill'].data.energy = 14; BD['fill'].data.color = (0.55, 0.45, 1.0)
hz.light('AREA', 'violet', (0.8, 1.6, 2.45), 40, (0.6, 0.42, 1.0), 1.6)
hz.light('POINT', 'nightlight', (1.9, 4.3, 0.25), 6, (1.0, 0.55, 0.25), 0.05)      # warm plug-in nightlight by the desk
hz.sphere('nl', (1.9, 4.42, 0.25), 0.04, hz.mat_emit('nlm', (1, 0.6, 0.3), 8))
outside = hz.plane('outside', (-0.6, 5.4, 1.5), (4, 3), hz.mat_emit('outm', (0.12, 0.16, 0.42), 1.0), rot=(R(90), 0, 0))
BD['quilt'].hide_render = True
hz.cube('frontwall', (0, -0.05, 1.3), (4.0, 0.1, 2.6), D.materials['bwp'])
quilt = hz.cube('quiltR6', (-0.48, 3.1, 0.8), (1.55, 1.12, 0.16), D.materials['bquilt'], bevel=0.06)

# ---------------------------------------------------------------- cast (R6 library)
lily = r6.Avatar('lily', 'kid', (0, 0, 0), 0.0, variant='R6C')
guest = r6.Avatar('guest', 'guest', (-1.62, 4.08, 0), R(17), variant='R6C')
for ob in D.objects:
    if ob.name.startswith(('bnstand', 'bclock', 'blamp', 'bshade', 'bbulb')):
        ob.hide_render = True
boo = hz.ghost_mascot('boo', (-1.3, 2.72, 0.7), 0.26, rot_z=R(-60))
lily.arm.rotation_mode = 'XYZ'

def lie(t, interp='CONSTANT'):
    f = hz.T(t)
    lily.arm.location = (-0.27, 3.1, 0.7); lily.arm.keyframe_insert('location', frame=f)
    lily.arm.rotation_euler = (R(-90), 0, R(90)); lily.arm.keyframe_insert('rotation_euler', frame=f)
    quilt.location = (-0.48, 3.1, 0.8); quilt.keyframe_insert('location', frame=f)

def sit(t):
    f = hz.T(t)
    lily.arm.location = (-1.38, 3.1, 0.08); lily.arm.keyframe_insert('location', frame=f)
    lily.arm.rotation_euler = (0, 0, R(90)); lily.arm.keyframe_insert('rotation_euler', frame=f)
    quilt.location = (-0.3, 3.1, 0.66); quilt.keyframe_insert('location', frame=f)

def vis(obj_root, spans):
    objs = [obj_root] + list(obj_root.children_recursive)
    for ob in objs:
        hz.key_hide(ob, 1, True)
        for a, b in spans:
            hz.key_hide(ob, hz.T(a), False); hz.key_hide(ob, hz.T(b), True)

def guest_vis(spans):
    for ob in [guest.arm] + list(guest.parts.values()) + [c for c in D.objects if c.name.startswith('guest_')]:
        hz.key_hide(ob, 1, True)
        for a, b in spans:
            hz.key_hide(ob, hz.T(a), False); hz.key_hide(ob, hz.T(b), True)

# polaroid under the door, and the same photo in her hand
PH = os.path.join(HERE, 'assets', 'ph_sleep.png')
if not PHOTO:
    pol = A.print_card('pol', PH, (2.12, 1.0, 0.004), 0.16, aspect=1.0, border=0.014, bottom=0.05, rot=(0, 0, R(95)), paper=(0.95, 0.95, 0.93))
    hz.key(pol, 'location', hz.T(S['L22'] + 0.25), Vector((2.14, 1.0, 0.004)), 'BEZIER')
    hz.key(pol, 'location', hz.T(S['L22'] + 1.35), Vector((1.6, 1.0, 0.004)), 'BEZIER')
    vis(pol, [(S['L22'], S['L23'])])
    pol2 = A.print_card('pol2', PH, (-0.86, 2.86, 1.02), 0.16, aspect=1.0, border=0.014, bottom=0.05, rot=(R(78), 0, R(-90)), paper=(0.95, 0.95, 0.93))
    vis(pol2, [(S['L23'], S['L24'])])
feet = [hz.cube('foot%d' % i, (2.32, 0.86 + i * 0.28, 0.04), (0.3, 0.13, 0.08), hz.mat('footm', (0.01, 0.01, 0.01), 0.3)) for i in range(2)]
for f_ in feet:
    hz.key_hide(f_, 1, True); hz.key_hide(f_, hz.T(S['L22']), False); hz.key_hide(f_, hz.T(S['L22'] + 1.6), True)
hz.key_energy(BD['hall'], 1, 0); hz.key_energy(BD['hall'], hz.T(S['L22'] - 0.1), 160); hz.key_energy(BD['hall'], hz.T(S['L23']), 0)

if PHOTO:   # the polaroid: her asleep, seen from the corner where he stands
    lie(0); lily.face(1, 'blink'); lily.pose(1, head=(0, 8, 0), arm_l=(0, 0, 0), arm_r=(0, 0, 0))
    hz.key(boo, 'location', 1, Vector((-1.25, 2.72, 0.72)), 'CONSTANT')
    guest_vis([])
    for ob in feet: ob.hide_render = True
    cam = D.objects.new('pcam', D.cameras.new('pcam')); hz.link(cam); sc.camera = cam
    cam.location = (0.2, 4.3, 1.75); hz.point_at(cam, Vector((-1.15, 3.0, 0.7))); cam.data.lens = 26
    hz.light('AREA', 'flash', (0.2, 4.25, 1.75), 110, (1, 1, 1), 0.12, rot=cam.rotation_euler[:])
    sc.render.resolution_x = sc.render.resolution_y = 1000
    sc.frame_set(1); sc.render.filepath = os.path.abspath(PHOTO)
    bpy.ops.render.render(write_still=True)
    sys.exit(0)

# ---------------------------------------------------------------- performance (times relative to D0)
# A  L21 'That night, I heard it.'  lying awake; a click and a flash from the corner
lie(0)
lily.face(0.0, 'neutral'); lily.blink(0.55, 'neutral'); lily.face(1.0, 'worried')
lily.pose(0.0, head=(0, 0, 0), arm_l=(0, 0, 0), arm_r=(0, 0, 0), leg_l=(0, 0, 0), leg_r=(0, 0, 0))
lily.pose(0.9, head=(0, 0, 0)); lily.pose(1.35, head=(0, 0, -28))             # turns her head toward the door
tf = S['L22'] - 0.75
lily.face(tf, 'shock'); lily.pose(tf, head=(0, 0, -28)); lily.pose(tf + 0.12, head=(-6, 0, 8))  # snaps toward the flash
flash = hz.light('AREA', 'cornerflash', (-1.05, 4.3, 2.15), 0, (1, 1, 1), 0.15, rot=(R(55), 0, R(160)))
hz.key_energy(flash, 1, 0); hz.key_energy(flash, hz.T(tf), 1400); hz.key_energy(flash, hz.T(tf) + 2, 300); hz.key_energy(flash, hz.T(tf) + 5, 0)
guest_vis([(tf, tf + 0.1), (S['L24'], D1 - D0 + 1)])                             # a silhouette in the flash, then only in L24
hz.key(boo, 'location', 1, Vector((-1.3, 2.72, 0.7)), 'CONSTANT')
# B  L22 'Something slid under my door.'  (floor-level, she is off screen)
# C  L23 'A photo of me, asleep. Taken from the corner of my room.'  sitting up, holding it
t2 = S['L23']
sit(t2)
lily.pose(t2 - 1 / 30, arm_l=(0, 0, 0), arm_r=(0, 0, 0), leg_l=(0, 0, 0), leg_r=(0, 0, 0), head=(-6, 0, 8))
lily.pose(t2, interp='CONSTANT', leg_l=(90, 0, 0), leg_r=(90, 0, 0), head=(14, 0, 0), arm_l=(70, -14, 0), arm_r=(72, -14, 0))
lily.face(t2, 'scared'); lily.blink(t2 + 1.3, 'scared')
lily.pose(t2 + 1.9, head=(14, 0, 0)); lily.pose(t2 + 2.5, head=(2, 0, 22)); lily.face(t2 + 2.4, 'terrified')   # eyes go to the corner
hz.key(boo, 'location', hz.T(t2), Vector((-1.62, 2.62, 0.68)), 'CONSTANT')
# D  L24 'Rule two. Never look for him in the room.'  frozen, trembling; he is behind her, out of focus
t3 = S['L24']
lily.pose(t3, head=(4, 0, 0), arm_l=(40, -6, 0), arm_r=(40, -6, 0)); lily.face(t3, 'terrified')
for i in range(12):
    lily.pose(t3 + 0.15 + i * 0.2, head=(4 + (i % 2) * 1.5, (-1) ** i * 1.2, 0))
guest.pose(t3, head=(16, 0, 8)); guest.pose(t3 + 2.0, head=(22, 0, -6)); guest.pose(S['L25'], head=(30, 0, 12))      # the faceless head tilts toward her
# E  L25 'So I didn't look.'  eyes shut, she hugs Boo; seen from his corner
t4 = S['L25']
lily.face(t4, 'blink'); lily.pose(t4, head=(28, 0, 0), arm_l=(62, 22, 0), arm_r=(62, 22, 0))
hz.key(boo, 'location', hz.T(t4), Vector((-1.02, 3.1, 0.9)), 'CONSTANT')
hz.key(boo, 'rotation_euler', hz.T(t4), Vector((0, 0, R(-90))), 'CONSTANT')

lap = hz.light('AREA', 'lap', (-0.95, 2.85, 1.75), 0, (0.75, 0.8, 1.0), 0.6)
hz.key_energy(lap, 1, 0); hz.key_energy(lap, hz.T(S['L23']), 14); hz.key_energy(lap, hz.T(S['L24']), 0)
for ob in (lily.arm, quilt):
    for fc in hz._fcurves(ob.animation_data.action):
        if fc.data_path in ('location', 'rotation_euler'):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'
# ---------------------------------------------------------------- camera: hard cut per line, constant drift in every hold
cam = D.objects.new('cam', D.cameras.new('cam')); hz.link(cam); sc.camera = cam
cam.data.dof.use_dof = True
def shot(t0, t1, p0, p1, l0, l1, lens0, lens1, fs, focus=None):
    f0, f1 = hz.T(t0), hz.T(t1) - 1
    for f, p, l, ln in ((f0, p0, l0, lens0), (f1, p1, l1, lens1)):
        cam.location = p; hz.point_at(cam, Vector(l))
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
        cam.data.lens = ln; cam.data.keyframe_insert('lens', frame=f)
        cam.data.dof.focus_distance = (Vector(focus or l) - Vector(p)).length
        cam.data.dof.keyframe_insert('focus_distance', frame=f)
        cam.data.dof.aperture_fstop = fs; cam.data.dof.keyframe_insert('aperture_fstop', frame=f)
    for fc in hz._fcurves(cam.animation_data.action) + hz._fcurves(cam.data.animation_data.action):
        for kp in fc.keyframe_points:
            if kp.co[0] in (f0, f1):
                kp.interpolation = 'LINEAR'
HEAD_LIE = (-1.55, 3.1, 0.86)
shot(0, S['L22'], (0.35, 1.35, 1.75), (-0.05, 1.75, 1.6), (-1.25, 3.05, 0.86), (-1.35, 3.05, 0.86), 30, 36, 4.0, HEAD_LIE)
shot(S['L22'], S['L23'], (1.0, 0.7, 0.12), (1.12, 0.76, 0.1), (1.9, 1.0, 0.04), (1.8, 1.0, 0.03), 24, 28, 2.8)
shot(S['L23'], S['L23'] + 1.95, (-1.5, 2.66, 1.52), (-1.42, 2.7, 1.47), (-0.86, 2.86, 1.02), (-0.86, 2.86, 1.02), 42, 50, 2.8)
shot(S['L23'] + 1.95, S['L24'], (-0.15, 2.85, 1.28), (-0.3, 2.9, 1.27), (-1.3, 3.1, 1.32), (-1.3, 3.1, 1.32), 40, 46, 2.4)
shot(S['L24'], S['L25'], (0.0, 2.45, 1.42), (-0.12, 2.52, 1.4), (-1.21, 3.34, 1.4), (-1.24, 3.36, 1.4), 32, 36, 1.8, (-1.3, 3.1, 1.32))
shot(S['L25'], D1 - D0 + 0.1, (0.9, 2.55, 1.95), (0.8, 2.62, 1.9), (-1.35, 3.5, 1.3), (-1.35, 3.5, 1.3), 24, 26, 4.0, (-1.3, 3.1, 1.1))
hz.run(o, END)

