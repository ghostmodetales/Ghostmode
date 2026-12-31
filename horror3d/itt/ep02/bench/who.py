import sys, os, runpy
HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(HERE)
sys.argv = [os.path.join(EP, 'ep02.py'), '--', '--place', 'ST', '--list', '1']
try: runpy.run_path(os.path.join(EP, 'ep02.py'), run_name='__main__')
except SystemExit: pass
import bpy
sc = bpy.context.scene; sc.frame_set(30)
for o in sc.objects:
    if o.name.startswith('rman'):
        print('OBJ', o.name, o.type, 'hide', o.hide_render, 'colls', [c.name for c in o.users_collection], 'parent', o.parent.name if o.parent else None, 'anim', bool(o.animation_data and o.animation_data.action))
import hz
for n in ('rman_Head', 'rman_Torso'):
    o = bpy.data.objects[n]
    for fc in hz._fcurves(o.animation_data.action):
        print('FC', n, fc.data_path, [(round(k.co[0]), k.co[1]) for k in fc.keyframe_points][:12])
for n in ('rman_Head', 'rman_Torso', 'rman_hair'):
    o = bpy.data.objects[n]; ad = o.animation_data
    print('AD', n, ad.action.name, getattr(ad, 'action_slot', None), [d.data_path for d in ad.drivers], 'users', ad.action.users)
    for f in (27, 28, 30, 40): sc.frame_set(f); print('  f', f, o.hide_render, o.evaluated_get(bpy.context.evaluated_depsgraph_get()).hide_render)
