"""3 character design previews: A classic R6, B R6 crafted, C R15. python preview.py -- --out dir [--spp N]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
import bpy, hz, r6
from mathutils import Vector, Matrix
R = math.radians
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opt = dict(zip(a[::2], a[1::2]))
OUT = opt.get('--out', '/tmp/r6prev'); SPP = int(opt.get('--spp', 64)); os.makedirs(OUT, exist_ok=True)
sc = hz.new_scene(spp=SPP, res=(1920, 1080), look='AgX - Punchy')
hz.world_color((0.02, 0.025, 0.05), 1.0)
# studio: floor + curved backdrop, cool/warm rim
floor = hz.plane('floor', (0, 0, 0), (30, 30), hz.mat('fl', (0.16, 0.17, 0.2), 0.55))
bd = hz.cube('back', (0, 3.2, 3), (30, 0.2, 6), hz.mat('wp', (0.1, 0.12, 0.2), 0.8))
hz.light('AREA', 'key', (-2.6, -3.2, 3.6), 900, (1.0, 0.86, 0.7), size=2.2, rot=(R(52), 0, R(-38)))
hz.light('AREA', 'fill', (3.2, -2.5, 2.0), 160, (0.6, 0.72, 1.0), size=3)
hz.light('AREA', 'rimL', (-2.4, 1.8, 2.6), 380, (0.3, 0.6, 1.0), size=1.0, rot=(R(-60), 0, R(-140)))
hz.light('AREA', 'rimR', (2.4, 1.8, 2.6), 380, (1.0, 0.45, 0.2), size=1.0, rot=(R(-60), 0, R(140)))
avs = []
for i, (var, x) in enumerate((('R6', -1.25), ('R6C', 0.0), ('R15', 1.25))):
    av = r6.Avatar('k' + var, 'kid', (x, 0, 0), R(-8 + i * 8), variant=var)
    av.face(1, 'worried')
    J = dict(arm_l=(34, -12, 0), arm_r=(34, -12, 0), head=(4, 6, -4))
    if var == 'R15':
        J.update(arm_l=(14, -10, 0), arm_r=(14, -10, 0), fore_l=(55, 0, 0), fore_r=(55, 0, 0))
    av.pose(1, **J)
    boo = hz.ghost_mascot('boo' + var, (0, 0, 0), height=0.34)
    bb = av.arm.data.bones['torso']
    P = av.arm.matrix_world @ bb.matrix_local @ Matrix.Translation((0, bb.length, 0))
    boo.parent = av.arm; boo.parent_type = 'BONE'; boo.parent_bone = 'torso'
    boo.matrix_parent_inverse = P.inverted() @ av.arm.matrix_world
    boo.location = (0, -0.4, 0.7)
    avs.append(av)
    lab = hz.mat_emit('lab%d' % i, (1, 1, 1), 2.0)
for i, t in enumerate(('A  CLASSIC R6', 'B  R6 CRAFTED', 'C  R15 ARTICULATED')):
    bpy.ops.object.text_add(location=(-1.25 + i * 1.25, -0.9, 0.01))
    o = bpy.context.object; o.data.body = t; o.data.size = 0.11; o.data.align_x = 'CENTER'
    o.data.materials.append(hz.mat_emit('lb%d' % i, (1, 1, 1), 1.5))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); hz.link(cam); sc.camera = cam
cam.data.lens = 40
cam.location = (0, -5.6, 1.55)
hz.point_at(cam, Vector((0, 0, 0.85)))
sc.frame_set(1)
sc.render.filepath = os.path.join(OUT, 'lineup.png'); bpy.ops.render.render(write_still=True)
# close-up of the three heads
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
cam.data.lens = 70; cam.location = (0, -4.2, 1.45); hz.point_at(cam, Vector((0, 0, 1.33)))
sc.render.filepath = os.path.join(OUT, 'heads.png'); bpy.ops.render.render(write_still=True)
print('PREVIEW DONE')
