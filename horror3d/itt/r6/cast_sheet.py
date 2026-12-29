"""Cast contact sheet (front / three-quarter / side) + expression sheet. python cast_sheet.py -- --out dir --spp N"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
import bpy, hz, r6
from mathutils import Vector, Matrix
R = math.radians
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opt = dict(zip(a[::2], a[1::2]))
OUT = opt.get('--out', '/tmp/cast'); SPP = int(opt.get('--spp', 32)); os.makedirs(OUT, exist_ok=True)
sc = hz.new_scene(spp=SPP, res=(2400, 1100), look='AgX - Punchy')
hz.world_color((0.05, 0.06, 0.09), 1.0)
hz.plane('floor', (0, 0, 0), (60, 60), hz.mat('fl', (0.2, 0.21, 0.24), 0.6))
hz.cube('back', (0, 4.0, 4), (60, 0.2, 8), hz.mat('wp', (0.14, 0.16, 0.22), 0.85))
hz.light('AREA', 'key', (-3, -5, 5), 1800, (1.0, 0.9, 0.78), size=4, rot=(R(45), 0, R(-30)))
hz.light('AREA', 'fill', (4, -4, 2.5), 400, (0.7, 0.8, 1.0), size=4, rot=(R(60), 0, R(40)))
hz.light('AREA', 'rim', (0, 3, 4), 700, (0.6, 0.7, 1.0), size=6, rot=(R(-40), 0, 0))
CAST = [('kid', 'Narrator (Lily)'), ('mom', 'Mom'), ('dad', 'Dad'), ('pell', 'Mr. Pell'), ('guest', 'The Guest')]
avs = []
for i, (d, lab) in enumerate(CAST):
    x = -3.2 + i * 1.6
    av = r6.Avatar(d, d, (x, 0, 0), 0.0, variant='R6C')
    av.face(1, 'neutral')
    av.pose(1, arm_l=(4, 4, 0), arm_r=(4, 4, 0))
    avs.append(av)
boo = hz.ghost_mascot('boo', (0, 0, 0), height=0.34)
k = avs[0]; bb = k.arm.data.bones['torso']
P = k.arm.matrix_world @ bb.matrix_local @ Matrix.Translation((0, bb.length, 0))
boo.parent = k.arm; boo.parent_type = 'BONE'; boo.parent_bone = 'torso'
boo.matrix_parent_inverse = P.inverted() @ k.arm.matrix_world
boo.location = (0, -0.38, 0.62)
k.pose(1, arm_l=(30, -12, 0), arm_r=(30, -12, 0))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); hz.link(cam); sc.camera = cam
cam.data.lens = 50
for view, rz in (('front', 0), ('threequarter', 35), ('side', 90)):
    for av in avs:
        av.arm.rotation_euler = (0, 0, R(rz))
    cam.location = (0, -10.5, 1.45); hz.point_at(cam, Vector((0, 0, 1.0)))
    sc.render.filepath = os.path.join(OUT, 'cast_%s.png' % view)
    bpy.ops.render.render(write_still=True)
# expression sheet: the narrator's head, 8 expressions
for av in avs:
    for o in [av.arm] + list(av.parts.values()):
        o.hide_render = True
boo.hide_render = True
for c in boo.children:
    c.hide_render = True
EX = ['neutral', 'worried', 'confused', 'dread', 'scared', 'gasp', 'panic', 'horrified', 'scream', 'cry']
heads = []
for i, e in enumerate(EX):
    av = r6.Avatar('x%d' % i, 'kid', (-2.79 + i * 0.62, 0, 0), 0.0, variant='R6C')
    av.face(1, e)
sc.render.resolution_x, sc.render.resolution_y = 2400, 560
cam.data.lens = 34; cam.location = (0, -6.2, 1.32); hz.point_at(cam, Vector((0, 0, 1.3)))
sc.render.filepath = os.path.join(OUT, 'faces.png'); bpy.ops.render.render(write_still=True)
print('CAST DONE')
