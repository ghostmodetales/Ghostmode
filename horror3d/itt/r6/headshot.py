"""Big 3/4 + side headshots for hair/face QC: python headshot.py -- --cast kid,mom --out dir [--expr e] [--spp n]"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
import bpy, hz, r6
R = math.radians
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opt = dict(zip(a[::2], a[1::2]))
OUT = opt.get('--out', '/tmp/hs'); os.makedirs(OUT, exist_ok=True)
CAST = opt.get('--cast', 'kid,mom,dad,pell').split(',')
ANG = [float(x) for x in opt.get('--ang', '25,100,200').split(',')]
sc = hz.new_scene(spp=int(opt.get('--spp', 16)), res=(560 * len(ANG), 620 * len(CAST)), look='AgX - Punchy')
hz.world_color((0.08, 0.09, 0.12), 1.0)
hz.cube('back', (0, 6.0, 0), (80, 0.2, 80), hz.mat('wp', (0.22, 0.24, 0.32), 0.85))
hz.light('AREA', 'key', (-3, -5, 3), 1400, (1.0, 0.9, 0.78), size=3, rot=(R(55), 0, R(-30)))
hz.light('AREA', 'fill', (4, -4, 0.5), 350, (0.7, 0.8, 1.0), size=3, rot=(R(80), 0, R(40)))
hz.light('AREA', 'rim', (0, 4, 3), 700, (0.6, 0.7, 1.0), size=5, rot=(R(-45), 0, 0))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); hz.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'
for i, d in enumerate(CAST):
    for j, rz in enumerate(ANG):
        av = r6.Avatar('%s%d' % (d, j), d, (0, 0, 0), R(rz), variant='R6C')
        av.face(1, opt.get('--expr', 'neutral'))
        H = av.hb + av.hh * 0.62
        av.arm.location = (j * 1.0, 0, -i * 1.1 - H)
        for n_, o_ in av.parts.items():
            if any(k in n_ for k in ('_torso', '_arm_', '_leg_', '_f')) and '_fine' not in n_ and '_fly' not in n_:
                o_.hide_render = True
ratio = (560 * len(ANG)) / (620 * len(CAST))
cam.data.ortho_scale = max(1.0 * len(ANG), 1.1 * len(CAST) * ratio) if ratio >= 1 else max(1.1 * len(CAST), len(ANG) / ratio)
cam.location = ((len(ANG) - 1) * 0.5, -8, -(len(CAST) - 1) * 0.55); cam.rotation_euler = (R(90), 0, 0)
sc.render.filepath = os.path.join(OUT, 'heads.png'); bpy.ops.render.render(write_still=True)
