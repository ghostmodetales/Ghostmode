import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
import bpy, hz, folk
from mathutils import Vector
R = math.radians
o = hz.cli()
sc = hz.new_scene(spp=24, look='AgX - Punchy', exposure=0.2)
hz.world_color((0.05, 0.06, 0.09), 1.0)
fl = hz.plane('floor', (0, 0, 0), (30, 30), hz.mat('fl', (0.25, 0.22, 0.2), 0.6))
wall = hz.plane('wall', (0, 4, 0), (30, 12), hz.mat('wl', (0.18, 0.2, 0.26), 0.8), rot=(R(90), 0, 0))
kid = folk.Folk('kid', 'kid', (-1.5, 0, 0), R(-15))
mom = folk.Folk('mom', 'mom', (-0.4, 0.4, 0), R(-5))
dad = folk.Folk('dad', 'dad', (0.75, 0.4, 0), R(10))
pell = folk.Folk('pell', 'pell', (1.9, 0.1, 0), R(20))
g = folk.guest('guest', (0.2, 2.2, 0), 0)
boo = hz.ghost_mascot('boo', (-1.9, -0.5, 0), 0.4, glow=0.2)
kid.face(0, 'happy'); mom.face(0, 'smile'); dad.face(0, 'neutral'); pell.face(0, 'suspicious')
kid.pose(0, shoR=(0, 0, 60), elbR=(0, 0, 30), neck=(0, 0, 10))
hz.light('AREA', 'key', (-3, -4, 4), 900, (1, 0.92, 0.82), 3, rot=(R(55), 0, R(-35)))
hz.light('AREA', 'rim', (3, 3, 3), 600, (0.6, 0.75, 1.0), 2, rot=(R(-60), 0, R(140)))
c = hz.Cam(lens=40)
c.cut(1, (0.2, -7.5, 1.6), (0.2, 0.5, 1.3))
hz.run(o, 1)
