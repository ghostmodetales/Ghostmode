"""farm speed test: a kid walks down a lit street set while the Guest watches. 1080x1920."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
import bpy, hz, folk
R = math.radians
o = hz.cli()
hz.new_scene(spp=24, look='AgX - Punchy', exposure=0.2)
hz.world_color((0.35, 0.45, 0.65), 1.0)
hz.plane('ground', (0, 0, 0), (60, 60), hz.mat('gr', (0.12, 0.2, 0.06), 0.8))
hz.plane('road', (0, 0, 0.005), (4, 60), hz.mat('rd', (0.05, 0.05, 0.055), 0.6))
for i in range(6):
    hz.cube('house%d' % i, (-6, -8 + i * 7, 2), (5, 5, 4), hz.mat('h%d' % i, (0.6, 0.35 + 0.05 * i, 0.25), 0.7), bevel=0.05)
kid = folk.Folk('kid', 'kid', (0, 0, 0))
kid.walk(0, 1.5, (0.5, 4, 0), (0.5, -1, 0))
kid.face(0, 'worried'); kid.blink(0.8, 'worried')
g = folk.guest('guest', (-2.5, 8, 0), math.radians(200))
hz.light('SUN', 'sun', (0, 0, 10), 3.5, (1, 0.85, 0.7), rot=(R(50), 0, R(-30)))
c = hz.Cam(lens=35)
c.shot(1, hz.T(1.5), (2.8, -5, 1.4), (2.4, -4.2, 1.3), (0.4, 2, 1.0), (0.4, 0, 1.0))
hz.run(o, hz.T(1.5))
