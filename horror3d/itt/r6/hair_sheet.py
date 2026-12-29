"""Hair/head QC sheet: kid, mom, dad, pell heads at front / 3-4 / side / back. python hair_sheet.py -- --out dir [--expr e]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
import bpy, hz, r6
from mathutils import Vector
R = math.radians
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opt = dict(zip(a[::2], a[1::2]))
OUT = opt.get('--out', '/tmp/hs'); os.makedirs(OUT, exist_ok=True)
CAST = opt.get('--cast', 'kid,mom,dad,pell').split(',')
sc = hz.new_scene(spp=int(opt.get('--spp', 12)), res=(400 * len(CAST), 1600), look='AgX - Punchy')
hz.world_color((0.08, 0.09, 0.12), 1.0)
hz.cube('back', (0, 3.0, 2), (40, 0.2, 8), hz.mat('wp', (0.2, 0.22, 0.3), 0.85))
hz.light('AREA', 'key', (-3, -5, 4), 1500, (1.0, 0.9, 0.78), size=3, rot=(R(50), 0, R(-30)))
hz.light('AREA', 'fill', (4, -4, 2.5), 400, (0.7, 0.8, 1.0), size=3, rot=(R(60), 0, R(40)))
hz.light('AREA', 'rim', (0, 3, 4), 600, (0.6, 0.7, 1.0), size=5, rot=(R(-40), 0, 0))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); hz.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'
ROWS = (0, 35, 90, 180)
avs = []
for i, d in enumerate(CAST):
    for j, rz in enumerate(ROWS):
        av = r6.Avatar('%s%d' % (d, j), d, (i * 1.2, 0, -j * 0.95 / 1.0), R(rz), variant='R6C')
        av.face(1, opt.get('--expr', 'neutral'))
        H = av.hb + av.hh * 0.5
        av.arm.location.z = -j * 1.0 - H
        for n_, o_ in av.parts.items():
            if any(k in n_ for k in ('_torso', '_arm_', '_leg_')):
                o_.hide_render = True
w = 1.2 * len(CAST)
cam.data.ortho_scale = max(w, 4.0) * (1.0 if len(CAST) >= 4 else 4.0 / w)
cam.location = ((len(CAST) - 1) * 0.6, -8, -1.5); cam.rotation_euler = (R(90), 0, 0)
sc.render.filepath = os.path.join(OUT, 'hair.png'); bpy.ops.render.render(write_still=True)
