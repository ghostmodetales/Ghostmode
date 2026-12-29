import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
import bpy, hz, folk, ashwood as A
R = math.radians
o = hz.cli()
hz.new_scene(spp=24, look='AgX - Punchy', exposure=0.0)
A.sky_world((0.12, 0.2, 0.45), (0.95, 0.5, 0.3), 0.8)
with A.Set('porch') as s:
    A.house('h', porch_lamp=True, night=True)
    A.yard('y')
    A.streetlight('sl', -5.5, -1.6, True)
    A.radio_tower('tw', (-30, 80, 8))
kid = folk.Folk('kid', 'kid', (0.2, 5.05, 0.5), R(0))
kid.face(0, 'smile'); kid.mats['top']
boo = hz.ghost_mascot('boo', (0.2, 4.76, 1.03), 0.3, glow=0.1)
kid.reach(0, 'L', (0.08, 4.78, 1.12), bend=60)
kid.reach(0, 'R', (0.32, 4.78, 1.12), bend=60)
g = folk.guest('guest', (0.32, 5.45, 0.5), 0)
g.pose(0, neck=(22, 0, 10), pelvis=(6, 0, 0))
g.reach(0, 'R', (0.5, 5.1, 1.5), bend=30, wrist=(-60, 0, 0))
hz.light('SUN', 'sun', (0, 0, 10), 1.5, (1, 0.6, 0.35), rot=(R(80), 0, R(-50)))
flash = hz.light('AREA', 'flash', (0.2, 1.2, 1.4), 120, (1, 1, 1), 0.3, rot=(R(90), 0, 0))
c = hz.Cam(lens=35)
import os as _o
if _o.environ.get('SIDE'): c.cut(1, (3.5, 5.2, 1.6), (0.3, 5.2, 1.5))
else: c.cut(1, (1.7, 2.7, 1.5), (0.3, 5.15, 1.75), 32)
hz.run(o, 1)
if _o.environ.get('DBG'):
    bpy.context.scene.frame_set(1)
    for n in ('guest_wristR', 'guest_palmR', 'guest_shoR', 'kid_shoR', 'kid_shoL', 'kid_head'):
        print('DBG', n, tuple(round(v, 3) for v in bpy.data.objects[n].matrix_world.translation))
