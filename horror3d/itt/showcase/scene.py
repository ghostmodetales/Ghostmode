"""R6 v3 SHOWCASE (owner brief 2026-12-30): 7 s night street in Ashwood, not an episode, not for posting.
Shows: layered hair, HD faces, fabric + 3D hood/cords/soles, light-linked face key + rim, contact shadows,
street kit (road markings, curbs, sidewalk, hedges, bushes, flowers, hydrant, stop sign, poles + wires),
house details, idle/breathing, eased reach, f-stop floor 4, frame QC.
Render: python scene.py -- --start 1 --end 211 --out frames   stills: -- --stills 1,3,5.5 --pct 25"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
import bpy, hz, r6, ashwood as A
from mathutils import Vector
R = math.radians
D = bpy.data
o = hz.cli()
END = hz.T(7.0)
sc = hz.new_scene(spp=14, look='AgX - Medium High Contrast', exposure=0.45)
sc.cycles.adaptive_threshold = 0.03
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5; sc.render.motion_blur_position = 'START'
# bloom-like glow on practicals comes from post; keep whites unclipped
hz.world_color((0.03, 0.04, 0.09), 1.0)

# ---------------------------------------------------------------- environment (house front y=7, street y=-4.5)
A.yard('y', season='summer', seed=7, fence_on=False)
for nm in ('ystreet', 'ycurb'):
    D.objects[nm].hide_render = True
A.house('h', wall_c=(0.32, 0.46, 0.52), roof_c=(0.12, 0.08, 0.08), door_c=(0.55, 0.08, 0.06), night=True, lit=('DL', 'L'), porch_lamp=True)
A.house_details('h')
with A.Set('n1', (12.5, 0.5, 0)):
    A.house('n', wall_c=(0.55, 0.42, 0.3), roof_c=(0.1, 0.1, 0.12), door_c=(0.1, 0.2, 0.35), night=True, lit=('R',), porch_lamp=False)
    A.house_details('n', gutter_c=(0.3, 0.3, 0.32))
A.street('st', length=70, y=-4.5)
A.hedge('hgL', (-3.2, 0.95, 0.1), 4.6); A.hedge('hgR', (3.2, 0.95, 0.1), 4.6)
A.bush('b1', (-4.4, 6.1, 0), 0.6, flowers=(0.85, 0.25, 0.4), seed=2); A.bush('b2', (4.4, 6.1, 0), 0.6, seed=5)
A.flower_bed('fb', (-2.6, 6.3, 0), 3.0); A.flower_bed('fb2', (2.6, 6.3, 0), 3.0, seed=9)
A.hydrant('hy', (-2.6, -0.4, 0.14))
A.sign('sg', (-9.0, -0.5, 0.14), 'STOP')
A.utility_poles('up', [-18, -6, 6, 18], y=-1.05)
A.streetlight('sl', x=-6.4, y=-1.55, on=True, energy=700)
A.streetlight('sl2', x=9.5, y=-1.55, on=True, energy=520)
hz.light('SUN', 'moon', (0, 0, 20), 0.55, (0.5, 0.58, 1.0), rot=(R(55), 0, R(160)))
hz.light('AREA', 'skyfill', (0, -8, 8), 120, (0.4, 0.5, 1.0), size=12, rot=(R(30), 0, 0))
A.sky_world(top=(0.02, 0.03, 0.09), horizon=(0.12, 0.1, 0.22), strength=1.0)

# ---------------------------------------------------------------- cast
lily = r6.Avatar('lily', 'kid', (-1.6, -0.4, 0.14), 0.0, variant='R6C')
guest = r6.Avatar('guest', 'guest', (-6.9, -0.6, 0.14), R(90), variant='R6C')
boo = hz.ghost_mascot('boo', (0, 0, 0), height=0.3)
lily.hug(boo, 0.0)
for av, kk, rr in ((lily, 5.0, 26.0), (guest, 2.5, 30.0)):
    av.face_light(key=kk, rim=rr); av.contact_shadow()

# action: she walks home along the sidewalk, stops, feels it, turns. He is under the far streetlight. Then he is closer.
lily.face(1, 'neutral')
lily.gait(0.0, 2.4, (-1.6, -0.4, 0.14), (0.9, -0.4, 0.14), arms=False)
lily.idle(2.4, 7.0, amp=1.2, seed=1, arms=False)
lily.face(2.6, 'confused')
lily.place(hz.T(3.0), None, R(90)); lily.place(hz.T(3.5), None, R(68), interp='BEZIER')   # half turn toward the lens
lily.pose(3.0, head=(0, 0, 0)); lily.pose(3.5, head=(-4, -62, 4))                         # looks back over her right shoulder
lily.face(3.4, 'dread'); lily.blink(4.2, 'dread')
lily.tremble(4.6, 7.0, amp=1.2, arms=False)
lily.face(5.6, 'terrified')
guest.idle(0.0, 7.0, amp=0.5, seed=3); guest.face(1, 'neutral')
guest.place(hz.T(5.2), Vector((-6.9, -0.6, 0.14)))
guest.place(hz.T(5.25), Vector((-3.6, -0.5, 0.14)), R(90))     # between cuts he has moved closer
guest.face(5.25, 'smile')
guest.pose(5.3, head=(8, 0, -10))      # head tilted, staring at her

# ---------------------------------------------------------------- camera: wide establishing / MCU turn / OTS reveal
cam = D.objects.new('cam', D.cameras.new('cam')); hz.link(cam); sc.camera = cam
cam.data.dof.use_dof = True
def shot(t0, t1, p0, p1, l0, l1, lens0, lens1, fs=4.0, focus=None):
    fs = max(4.0, fs) if fs > 0 else -fs           # v3 f-stop floor 4 (negative = deliberate shallow focus)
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
shot(0.0, 2.6, (2.9, -4.3, 1.05), (2.5, -4.0, 1.1), (-0.8, 1.6, 1.7), (0.2, 1.2, 1.55), 22, 24, 5.6, (-0.4, -0.4, 1.2))
shot(2.6, 5.2, (2.1, -2.6, 1.45), (1.95, -2.4, 1.42), (0.8, -0.42, 1.25), (0.8, -0.42, 1.28), 30, 34, 4.0)
shot(5.2, 7.0, (1.8, 0.3, 1.72), (1.7, 0.28, 1.7), (-3.6, -0.5, 1.75), (-3.6, -0.5, 1.8), 30, 34, 4.0, (-3.6, -0.5, 1.8))

if o.get('qc'):
    r6.frame_check(cam, [lily, guest], [hz.T(x) for x in (0.5, 1.5, 2.3, 3.0, 4.0, 5.0, 5.6, 6.5)])
    sys.exit(0)
hz.run(o, END)
