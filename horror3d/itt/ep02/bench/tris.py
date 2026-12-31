import sys, os, runpy, collections
HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(HERE)
P = sys.argv[sys.argv.index('--') + 1]
sys.argv = [os.path.join(EP, 'ep02.py'), '--', '--place', P, '--engine', 'eevee', '--list', '1']
try: runpy.run_path(os.path.join(EP, 'ep02.py'), run_name='__main__')
except SystemExit: pass
import bpy
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
rows = []
for o in sc.objects:
    if o.type != 'MESH': continue
    ev = o.evaluated_get(dg); m = ev.to_mesh(); m.calc_loop_triangles(); n = len(m.loop_triangles); ev.to_mesh_clear()
    sub = [(md.levels, md.render_levels) for md in o.modifiers if md.type == 'SUBSURF']
    rows.append((n, o.name, sub, len(o.data.polygons)))
rows.sort(reverse=True)
pre = collections.Counter()
for n, nm, s, b in rows: pre[nm.rstrip('0123456789.').split('_')[0][:6]] += n
print('TOTAL', sum(r[0] for r in rows)); print('PREFIX', pre.most_common(20)); print('TOP', rows[:25])
