"""The Guest QC: neutral / grin / gape, front + 3-4, plus the kid reaching and recoiling. python guest_sheet.py -- --out dir"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
import bpy, hz, r6
from mathutils import Vector
R = math.radians
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opt = dict(zip(a[::2], a[1::2]))
OUT = opt.get('--out', '/tmp/gs'); os.makedirs(OUT, exist_ok=True)
sc = hz.new_scene(spp=int(opt.get('--spp', 14)), res=(2000, 1400), look='AgX - Punchy')
hz.world_color((0.03, 0.035, 0.08), 1.0)
hz.plane('floor', (0, 0, 0), (60, 60), hz.mat('fl', (0.12, 0.1, 0.1), 0.6))
hz.cube('back', (0, 3.0, 4), (60, 0.2, 8), hz.mat('wp', (0.12, 0.14, 0.26), 0.85))
hz.light('AREA', 'moon', (-3, -4, 5), 900, (0.6, 0.7, 1.0), size=3, rot=(R(45), 0, R(-30)))
hz.light('AREA', 'warm', (4, -3, 1.5), 300, (1.0, 0.6, 0.3), size=2, rot=(R(75), 0, R(50)))
hz.light('AREA', 'rim', (0, 2.5, 4), 900, (0.6, 0.5, 1.0), size=4, rot=(R(-40), 0, 0))
for i, (e, rz) in enumerate((('neutral', 0), ('smile', 0), ('scream', 0), ('smile', 35))):
    g = r6.Avatar('g%d' % i, 'guest', (-3.6 + i * 1.9, 0.6, 0), R(rz), variant='R6C')
    g.face(1, e)
    g.pose(1, head=(14, 0, 18 if i % 2 else -10), torso=(8, 0, 0), arm_l=(6, 2, 0), arm_r=(16, -2, 0))
k = r6.Avatar('kid', 'kid', (3.9, -0.6, 0), R(-30), variant='R6C')
k.face(1, 'horrified'); k.recoil(1.0 / 30 * 0 + 0.3)
sc.frame_set(r6.hz.T(0.3) + 3)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); hz.link(cam); sc.camera = cam
cam.data.lens = 32; cam.location = (0.2, -9.5, 1.6); hz.point_at(cam, Vector((0.2, 0, 1.45)))
sc.render.filepath = os.path.join(OUT, 'guest.png'); bpy.ops.render.render(write_still=True)
