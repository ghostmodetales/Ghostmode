"""Controlled look comparison (owner brief 2026-12-30, Phase 9). SAME street, character, camera move and action;
only the look changes:  --look A  = our current v3 cinematic look (R6C bevels, expressive decals, dusk, DOF f/4)
                        --look B  = game look, day   (near-sharp parts, game decals, matte plastic, bright sky, sun)
                        --look C  = game look, night (same as B + cool moon, warm practicals, light-linked face light)
5 s = 151 frames.  Render: python scene.py -- --look B --start 1 --end 151 --out frames   still: -- --look B --stills 3.6"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
import bpy, hz, r6, ashwood as A
from mathutils import Vector
R = math.radians
D = bpy.data
o = hz.cli()
LOOK = (o.get('look') or os.environ.get('LOOK') or 'B').upper()
END = hz.T(5.0)
GAME = LOOK in ('B', 'C', 'D')
NIGHT = LOOK in ('A', 'C', 'D')          # D = v6 golden dusk: sun still up, practicals already on
sc = hz.new_scene(spp=14, look='AgX - Medium High Contrast' if LOOK == 'A' else 'AgX - Punchy',
                  exposure={'A': 0.45, 'B': 0.0, 'C': 0.55, 'D': 0.2}[LOOK])
sc.cycles.adaptive_threshold = 0.03
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.35; sc.render.motion_blur_position = 'START'

# ---------------------------------------------------------------- environment (identical in A/B/C)
A.yard('y', season='summer', seed=7, fence_on=False)
for nm in ('ystreet', 'ycurb'):
    D.objects[nm].hide_render = True
def _col(mn, c):
    for n in D.materials[mn].node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED' and not n.inputs['Base Color'].is_linked:
            n.inputs['Base Color'].default_value = tuple(c) + (1,)
        if n.type == 'VALTORGB':
            for k, el in enumerate(n.color_ramp.elements):
                el.color = tuple(x * (0.8 + 0.25 * k) for x in c) + (1,)
if GAME:                                            # brighter, cleaner game palette (same geometry)
    _col('ylawn', (0.14, 0.4, 0.06)); _col('yleafA', (0.1, 0.38, 0.06)); _col('yleafB', (0.2, 0.5, 0.08))
    pm = hz.mat('picket', (0.92, 0.92, 0.9), 0.55)             # white picket fence BEHIND the sidewalk (front of the lawn)
    for i in range(-24, 25):
        if abs(i) < 2: continue
        hz.cube('pk%d' % i, (i * 0.36, 1.05, 0.6), (0.1, 0.05, 0.95), pm, bevel=0.01)
    for z_ in (0.4, 0.85):
        hz.cube('pkr%g' % z_, (0, 1.08, z_), (17.5, 0.04, 0.07), pm)
wall = (0.62, 0.78, 0.92) if GAME else (0.32, 0.46, 0.52)
A.house('h', wall_c=wall, roof_c=(0.32, 0.14, 0.1) if GAME else (0.12, 0.08, 0.08), door_c=(0.75, 0.1, 0.08),
        night=NIGHT, lit=('DL', 'L'), porch_lamp=NIGHT)
A.house_details('h')
with A.Set('n1', (12.5, 0.5, 0)):
    A.house('n', wall_c=(0.95, 0.85, 0.55) if GAME else (0.55, 0.42, 0.3), roof_c=(0.12, 0.2, 0.35) if GAME else (0.1, 0.1, 0.12),
            door_c=(0.1, 0.3, 0.55), night=NIGHT, lit=('R',), porch_lamp=False)
    A.house_details('n', gutter_c=(0.9, 0.9, 0.9))
A.street('st', length=70, y=-4.5)
A.hedge('hgL', (-3.2, 1.6, 0.1), 4.6, col=(0.08, 0.3, 0.06) if GAME else (0.05, 0.14, 0.04))
A.hedge('hgR', (3.2, 1.6, 0.1), 4.6, col=(0.08, 0.3, 0.06) if GAME else (0.05, 0.14, 0.04))
A.bush('b1', (-4.4, 6.1, 0), 0.6, flowers=(0.9, 0.25, 0.45), seed=2); A.bush('b2', (4.4, 6.1, 0), 0.6, seed=5)
A.flower_bed('fb', (-2.6, 6.3, 0), 3.0); A.flower_bed('fb2', (2.6, 6.3, 0), 3.0, seed=9)
A.hydrant('hy', (3.4, -0.4, 0.14))
A.utility_poles('up', [-18, -6, 6, 18], y=-1.05)
A.streetlight('sl', x=-6.4, y=-1.55, on=NIGHT, energy=700)
A.streetlight('sl2', x=9.5, y=-1.55, on=NIGHT, energy=520)
if LOOK == 'A':                                     # the v3 showcase lighting, unchanged
    hz.light('SUN', 'moon', (0, 0, 20), 0.55, (0.5, 0.58, 1.0), rot=(R(55), 0, R(160)))
    hz.light('AREA', 'skyfill', (0, -8, 8), 120, (0.4, 0.5, 1.0), size=12, rot=(R(30), 0, 0))
    A.sky_world(top=(0.02, 0.03, 0.09), horizon=(0.12, 0.1, 0.22), strength=1.0)
elif LOOK == 'B':                                   # game day: high sun, crisp soft-edged shadows, blue sky fill
    s_ = hz.light('SUN', 'sun', (0, 0, 20), 4.2, (1.0, 0.96, 0.9), rot=(R(42), 0, R(-35)))
    s_.data.angle = R(3.0)
    A.sky_world(top=(0.04, 0.22, 0.85), horizon=(0.42, 0.66, 1.0), strength=1.1)
elif LOOK == 'D':                                   # v6 golden dusk (owner 2026-12-31: brighter ambient, richer colour, soft shadows)
    s_ = hz.light('SUN', 'sun', (0, 0, 20), 3.2, (1.0, 0.72, 0.45), rot=(R(68), 0, R(-62)))     # low warm sun
    s_.data.angle = R(4.0)                                                                           # soft shadow edge
    hz.light('AREA', 'skyfill', (0, -9, 9), 420, (0.62, 0.62, 1.0), size=16, rot=(R(32), 0, 0))     # lavender sky fill = ambient
    hz.light('AREA', 'bounce', (0, -14, 1.5), 260, (1.0, 0.75, 0.6), size=14, rot=(R(88), 0, 0))    # warm street bounce on faces
    A.sky_world(top=(0.16, 0.2, 0.62), horizon=(1.0, 0.56, 0.42), strength=1.25)
else:                                               # game night: cool moon + bright-enough sky, warm practicals
    m_ = hz.light('SUN', 'moon', (0, 0, 20), 1.1, (0.62, 0.72, 1.0), rot=(R(48), 0, R(-35)))
    m_.data.angle = R(3.0)
    hz.light('AREA', 'skyfill', (0, -8, 8), 160, (0.45, 0.55, 1.0), size=12, rot=(R(30), 0, 0))
    A.sky_world(top=(0.05, 0.08, 0.22), horizon=(0.16, 0.22, 0.45), strength=1.0)

if os.environ.get('LOOKDEV_ENV_ONLY'):          # reuse the approved environment + lighting (character turnarounds)
    raise SystemExit(0)
# ---------------------------------------------------------------- the same action in every look
kw = dict(variant='R6C', look='game') if GAME else dict(variant='R6C')
lily = r6.Avatar('lily', 'kid', (-1.2, -0.4, 0.14), 0.0, **kw)
boo = hz.ghost_mascot('boo', (0, 0, 0), height=0.3)
lily.hug(boo, 0.0)
lily.contact_shadow()
if NIGHT:
    lily.face_light(key=5.0, rim=26.0)
lily.face(1, 'neutral')
lily.gait(0.0, 2.5, (-1.2, -0.4, 0.14), (1.1, -0.4, 0.14), arms=False)
lily.idle(2.5, 5.0, amp=1.1, seed=1, arms=False)
lily.place(hz.T(2.6), None, R(90)); lily.place(hz.T(3.1), None, R(62), interp='BEZIER')
lily.pose(2.6, head=(0, 0, 0)); lily.pose(3.1, head=(-4, -58, 4))       # looks back over her shoulder
lily.face(2.75, 'uneasy'); lily.face(3.4, 'dread')

# ---------------------------------------------------------------- one camera move (SNX: linear push ~16 %, slight roll)
cam = D.objects.new('cam', D.cameras.new('cam')); hz.link(cam); sc.camera = cam
cam.data.lens = 32
cam.data.dof.use_dof = (LOOK == 'A'); cam.data.dof.aperture_fstop = 4.0
p0, p1 = Vector((2.7, -2.95, 1.25)), Vector((2.35, -2.55, 1.24))
for f, p, roll, tgt in ((1, p0, 0.0, Vector((-0.2, -0.4, 1.0))), (END, p1, R(3.0), Vector((0.9, -0.4, 1.05)))):
    cam.location = p; hz.point_at(cam, tgt); cam.rotation_euler.rotate_axis('Z', roll)
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    cam.data.dof.focus_distance = (tgt - p).length; cam.data.dof.keyframe_insert('focus_distance', frame=f)
for fc in hz._fcurves(cam.animation_data.action):
    for kp in fc.keyframe_points:
        kp.interpolation = 'LINEAR'
if o.get('qc'):
    r6.frame_check(cam, [lily], [hz.T(x) for x in (0.2, 1.5, 2.6, 3.6, 4.8)]); sys.exit(0)
hz.run(o, END)
