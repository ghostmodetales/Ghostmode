import bpy, time, sys, math
vol = sys.argv[-1] == 'vol'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; r = sc.render
r.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=24; sc.cycles.use_denoising=True
sc.cycles.use_adaptive_sampling=True; sc.cycles.max_bounces=4
r.resolution_x, r.resolution_y = 1080, 1920
sc.view_settings.view_transform='AgX'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.01,0.01,0.02,1)
if vol:
    n=w.node_tree.nodes; v=n.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value=0.02
    w.node_tree.links.new(v.outputs[0], n['World Output'].inputs['Volume'])
# corridor
def box(name, loc, scale, col):
    bpy.ops.mesh.primitive_cube_add(location=loc); o=bpy.context.object; o.scale=scale; o.name=name
    m=bpy.data.materials.new(name); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=col+(1,)
    o.data.materials.append(m); return o
box('floor',(0,0,-0.05),(1.2,8,0.05),(0.2,0.15,0.1)); box('wl',(-1.2,0,1.3),(0.05,8,1.3),(0.3,0.28,0.25)); box('wr',(1.2,0,1.3),(0.05,8,1.3),(0.3,0.28,0.25)); box('ceil',(0,0,2.6),(1.2,8,0.05),(0.3,0.3,0.3))
for i in range(4):
    bpy.ops.object.light_add(type='SPOT', location=(0,-4+i*2.6,2.5)); l=bpy.context.object; l.data.energy=150; l.data.color=(1,0.6,0.3); l.data.spot_size=1.2
bpy.ops.object.camera_add(location=(0,-7,1.5), rotation=(math.radians(88),0,0)); sc.camera=bpy.context.object
bpy.context.object.data.lens=24
r.filepath='/tmp/claude-0/-home-user/24a311ee-bfcb-52d1-a40f-9e1398c53b09/scratchpad/speed_%s.png'%('vol' if vol else 'novol')
t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER_SEC', round(time.time()-t,1), 'vol' if vol else 'novol')
