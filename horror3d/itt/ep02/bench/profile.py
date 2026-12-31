"""Profile EP02 render cost: build one place, print scene stats, time one frame under several settings."""
import sys, os, time, runpy
HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(HERE)
a = sys.argv[sys.argv.index('--') + 1:]
PLACE, FRAME = a[0], int(a[1]); TESTS = a[2].split(',')
sys.argv = [os.path.join(EP, 'ep02.py'), '--', '--place', PLACE, '--list', '1']
t = time.time()
try:
    runpy.run_path(os.path.join(EP, 'ep02.py'), run_name='__main__')
except SystemExit:
    pass
print('BUILD %.1fs' % (time.time() - t), flush=True)
import bpy
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
sc.frame_set(FRAME)
nobj = len([o for o in sc.objects]); tris = 0
for o in sc.objects:
    if o.type == 'MESH' and not o.hide_render:
        ev = o.evaluated_get(dg); m = ev.to_mesh(); m.calc_loop_triangles(); tris += len(m.loop_triangles); ev.to_mesh_clear()
lights = [o for o in sc.objects if o.type == 'LIGHT']
imgs = [(i.name, i.size[0], i.size[1]) for i in bpy.data.images if i.size[0]]
print('OBJ', nobj, 'TRIS', tris, 'LIGHTS', len(lights), 'MESHDATA', len(bpy.data.meshes), 'MATS', len(bpy.data.materials))
print('IMAGES', len(imgs), 'MPIX %.0f' % (sum(w * h for _, w, h in imgs) / 1e6), sorted(imgs, key=lambda x: -x[1] * x[2])[:8])
c = sc.cycles; r = sc.render
print('CFG spp', c.samples, 'adapt', c.adaptive_threshold, 'bounces', c.max_bounces, 'mblur', r.use_motion_blur, 'denoise', c.use_denoising, 'res', r.resolution_x, r.resolution_y, r.resolution_percentage, flush=True)
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
base = dict(spp=c.samples, mb=r.use_motion_blur, b=c.max_bounces)
def run(name):
    c.samples = base['spp']; r.use_motion_blur = base['mb']; c.max_bounces = base['b']; r.resolution_percentage = 100
    r.engine = 'CYCLES'
    for tok in name.split('+'):
        if tok.startswith('spp'): c.samples = int(tok[3:])
        elif tok == 'nomb': r.use_motion_blur = False
        elif tok.startswith('bnc'): c.max_bounces = int(tok[3:]); c.diffuse_bounces = min(2, int(tok[3:]))
        elif tok.startswith('pct'): r.resolution_percentage = int(tok[3:])
        elif tok == 'eevee': r.engine = 'BLENDER_EEVEE'
        elif tok == 'lean':
            sys.path.insert(0, HERE); import eevee_cfg; eevee_cfg.lean_eevee(sc)
        elif tok == 'opt':
            sys.path.insert(0, HERE); import eevee_cfg; print('OPT shadows-off', eevee_cfg.lights_opt(sc), 'offstage-hidden', eevee_cfg.hide_offstage(sc), 'joined', eevee_cfg.join_static(sc), flush=True)
        elif tok == 'lean0':
            sys.path.insert(0, HERE); import eevee_cfg; eevee_cfg.lean_eevee(sc, False)
        elif tok == 'wb': r.engine = 'BLENDER_WORKBENCH'
    r.filepath = os.path.join(HERE, 'out', '%s_%s_%d.png' % (PLACE, name, FRAME))
    t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
    print('TIME %-22s %.1fs' % (name, dt), flush=True)
for n in TESTS:
    if n.startswith('seq'):
        # seqN+opts: render N consecutive frames as one animation job (steady state)
        N=int(n.split('+')[0][3:]); opts='+'.join(n.split('+')[1:])
        r.engine='BLENDER_EEVEE'; sys.path.insert(0, HERE); import eevee_cfg; eevee_cfg.lean_eevee(sc, 'lean0' not in opts)
        if 'nosub' in opts:
            for ob in sc.objects:
                for m in getattr(ob,'modifiers',[]):
                    if m.type=='SUBSURF': m.render_levels=0; m.levels=0
                if ob.animation_data:
                    for d in list(ob.animation_data.drivers):
                        if 'Subdivision' in d.data_path: ob.driver_remove(d.data_path)
        if 'opt' in opts: print('OPT', eevee_cfg.lights_opt(sc), eevee_cfg.hide_offstage(sc), eevee_cfg.join_static(sc), flush=True)
        sc.frame_start, sc.frame_end = FRAME, FRAME+N-1; r.filepath=os.path.join(HERE,'out','seq_')
        t=time.time(); bpy.ops.render.render(animation=True); dt=time.time()-t
        print('TIME %-22s %.1fs total, %.2fs/frame' % (n, dt, dt/N), flush=True)
    else:
        run(n)
