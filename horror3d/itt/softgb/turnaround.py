"""Character model turnarounds (owner brief 2026-12-30): front / three-quarter / side of each cast member,
rendered natively at 1080x1920 in the APPROVED Test B daylight environment (lighting not changed).

  SOFTGB_DIR=... python turnaround.py -- --chars kid,mom,pell --out DIR [--spp 48] [--pct 100] [--views front,three_quarter,side]
Textures come from paint.py (SG_TEX, default /home/user/softgb_private/tex).
"""
import sys, os, math, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
o = dict(zip([a.lstrip('-') for a in argv[0::2]], argv[1::2]))
os.environ['LOOK'] = 'B'; os.environ['LOOKDEV_ENV_ONLY'] = '1'
try:
    runpy.run_path(os.path.join(HERE, '..', 'lookdev', 'scene.py'), run_name='__main__')
except SystemExit:
    pass
import bpy, hz, softgb
from mathutils import Vector
R = math.radians
D = bpy.data
sc = bpy.context.scene
sc.render.use_motion_blur = False
sc.cycles.samples = int(o.get('spp', 48)); sc.render.resolution_percentage = int(o.get('pct', 100))
TEX = os.environ.get('SG_TEX', '/home/user/softgb_private/tex')
OUT = o.get('out', 'turn'); os.makedirs(OUT, exist_ok=True)
VIEWS = {'front': R(180), 'three_quarter': R(180 - 38), 'side': R(90)}      # the camera looks toward +Y
X0, Y0, Z0 = 0.9, -0.4, 0.14
cam = D.objects.new('cam', D.cameras.new('cam')); hz.link(cam); sc.camera = cam
cam.data.lens = 50
for ch in o.get('chars', 'kid,mom,pell').split(','):
    a = softgb.spawn('c_' + ch, ch, TEX, loc=(X0, Y0, Z0), rot_z=R(180), face=o.get('face', 'neutral'))
    h = a.height
    d = h * 1.72 / 0.72                      # 9:16 is width-limited: the 4-stud arm span needs ~1.7x the height
    zc = Z0 + h * 0.5
    cam.location = Vector((X0 + d * 0.12, Y0 - d, Z0 + h * 0.62))
    hz.point_at(cam, Vector((X0, Y0, zc)))
    for v in o.get('views', 'front,three_quarter,side').split(','):
        a.rig.rotation_euler = (0, 0, VIEWS[v])
        bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(OUT, '%s_%s.png' % (ch, v))
        bpy.ops.render.render(write_still=True)
        print('TURN', ch, v, flush=True)
    for ob in list(a.coll.all_objects):
        ob.hide_render = True
