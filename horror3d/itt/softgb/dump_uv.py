import bpy, sys, json
p = sys.argv[sys.argv.index('--') + 1]; out = sys.argv[sys.argv.index('--') + 2]
with bpy.data.libraries.load(p, link=False) as (src, dst):
    dst.collections = ['Starter Blocky Rig']
c = bpy.data.collections['Starter Blocky Rig']; bpy.context.scene.collection.children.link(c)
arm = [o for o in c.objects if o.type == 'ARMATURE'][0]; arm.data.pose_position = 'REST'
bpy.context.view_layer.update()
D = {}
for o in c.objects:
    if o.type != 'MESH' or not o.data.polygons: continue
    me = o.data; M = o.matrix_world; N = M.to_3x3().inverted().transposed()
    rec = dict(hide=o.hide_render, uvs={})
    for uvn in me.uv_layers.keys():
        uv = me.uv_layers[uvn].data
        rec['uvs'][uvn] = [dict(n=list((N @ f.normal).normalized()), uv=[list(uv[i].uv) for i in f.loop_indices],
                             co=[list(M @ me.vertices[me.loops[i].vertex_index].co) for i in f.loop_indices]) for f in me.polygons]
    D[o.name] = rec
    print(o.name, 'hide', o.hide_render, 'uvs', list(me.uv_layers.keys()), 'mat', [m.name for m in me.materials if m])
json.dump(D, open(out, 'w'))
