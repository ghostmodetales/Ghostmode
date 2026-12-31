import sys, os, runpy, collections
HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(HERE)
PLACE = sys.argv[sys.argv.index('--') + 1]
sys.argv = [os.path.join(EP, 'ep02.py'), '--', '--place', PLACE, '--list', '1']
try: runpy.run_path(os.path.join(EP, 'ep02.py'), run_name='__main__')
except SystemExit: pass
import bpy
sc = bpy.context.scene
by = collections.Counter(); cnt = collections.Counter(); big = []
for o in sc.objects:
    if o.type != 'MESH': continue
    n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    mods = [m.type for m in o.modifiers]
    pre = o.name.split('_')[0].split('.')[0]
    by[pre] += n; cnt[pre] += 1; big.append((n, o.name, mods))
print('TOP PREFIX', by.most_common(15)); print('COUNT', cnt.most_common(12))
print('TOP OBJ', sorted(big, reverse=True)[:12])
L = [(o.name, o.data.type, round(o.data.energy, 1), getattr(o.data, 'use_shadow', None)) for o in sc.objects if o.type == 'LIGHT']
print('LIGHTS', L)
print('CURVES', len([o for o in sc.objects if o.type == 'CURVE']), 'OTHER', collections.Counter(o.type for o in sc.objects))
