"""v3 lighting QC: the same moonlit night street, faces without / with face_light + contact shadows.
python nightlight.py -- --out dir --spp N   -> night_off.png, night_on.png (1080x1920)"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
import bpy, hz, r6
from mathutils import Vector
R = math.radians
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opt = dict(zip(a[::2], a[1::2]))
OUT = opt.get('--out', '/tmp/night'); SPP = int(opt.get('--spp', 16)); PCT = int(opt.get('--pct', 50)); os.makedirs(OUT, exist_ok=True)
sc = hz.new_scene(spp=SPP, res=(1080, 1920), look='AgX - Medium High Contrast', exposure=0.3)
sc.render.resolution_percentage = PCT
hz.world_color((0.02, 0.025, 0.05), 1.0)
hz.plane('road', (0, 0, 0), (40, 40), hz.mat('asph', (0.05, 0.05, 0.055), 0.8))
hz.cube('wall', (0, 5, 2), (20, 0.3, 4), hz.mat('wall', (0.18, 0.15, 0.13), 0.9))
hz.light('SUN', 'moon', (0, 0, 10), 0.35, (0.55, 0.62, 1.0), rot=(R(50), 0, R(150)))
hz.light('POINT', 'porch', (2.4, 3.6, 2.6), 60, (1.0, 0.62, 0.3), size=0.15)
kid = r6.Avatar('kid', 'kid', (-0.45, 0, 0), R(-15), variant='R6C')
dad = r6.Avatar('dad', 'dad', (0.55, 0.4, 0), R(15), variant='R6C')
for av in (kid, dad):
    av.face(1, 'scared'); av.pose(1, arm_l=(6, 4, 0), arm_r=(6, 4, 0))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); hz.link(cam); sc.camera = cam
cam.data.lens = 35; cam.location = (0.3, -4.6, 1.35); hz.point_at(cam, Vector((0.05, 0.2, 1.05)))
sc.render.filepath = os.path.join(OUT, 'night_off.png'); bpy.ops.render.render(write_still=True)
for av in (kid, dad):
    av.face_light(key=6, rim=22); av.contact_shadow()
sc.render.filepath = os.path.join(OUT, 'night_on.png'); bpy.ops.render.render(write_still=True)
