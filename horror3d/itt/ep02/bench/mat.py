import sys, os, runpy
HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(HERE)
sys.argv = [os.path.join(EP, 'ep02.py'), '--', '--place', 'ST', '--list', '1']
try: runpy.run_path(os.path.join(EP, 'ep02.py'), run_name='__main__')
except SystemExit: pass
import bpy
m = bpy.data.materials['rman_mat']
for n in m.node_tree.nodes:
    print('N', n.name, n.bl_idname, getattr(getattr(n, 'image', None), 'name', ''), getattr(n, 'data_type', ''), getattr(n,'blend_type',''))
for l in m.node_tree.links:
    print('L', l.from_node.name, l.from_socket.name, '->', l.to_node.name, l.to_socket.name)
o = bpy.data.objects['rman_Torso']; print('UV', [u.name for u in o.data.uv_layers], 'PT', o.parent_type, o.parent_bone)
import collections
c = collections.Counter()
for mm in bpy.data.materials:
    if not mm.node_tree: continue
    b = next((n for n in mm.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
    if b is None: c['nobsdf'] += 1; continue
    lk = b.inputs['Base Color'].links
    c['linked' if lk else 'flat'] += 1
    if lk and not any(n.bl_idname=='ShaderNodeTexImage' for n in mm.node_tree.nodes): c['procedural'] += 1
print('MATS', c)
