import bpy
def lean_eevee(sc, shadows=True):
    e = sc.eevee
    for k, v in dict(taa_render_samples=1, use_shadows=shadows, use_raytracing=False, use_gtao=False,
                     use_volumetric_shadows=False, shadow_ray_count=1, shadow_step_count=1,
                     use_shadow_jitter_viewport=False, shadow_resolution_scale=0.25, volumetric_samples=4).items():
        if hasattr(e, k):
            try: setattr(e, k, v)
            except Exception as ex: print('skip', k, ex)
    sc.render.use_motion_blur = False
    for l in bpy.data.lights:
        if hasattr(l, 'use_shadow_jitter'): l.use_shadow_jitter = False

KEY_SHADOW = ('sun', 'slsl', 'sl2sl', 'sl3sl', 'slA_boost', 'kpend', 'kshadowkey', 'moon')
def lights_opt(sc, keep=KEY_SHADOW):
    n = 0
    for o in sc.objects:
        if o.type == 'LIGHT' and not any(o.name.startswith(k) for k in keep):
            o.data.use_shadow = False; n += 1
    return n

def animated(o):
    ad = o.animation_data
    return bool(ad and (ad.action or ad.drivers))

def join_static(sc):
    """merge static, unanimated, unparented-to-anything-animated meshes by material (fewer draw calls)"""
    import collections
    def chain_static(o):
        while o:
            if animated(o) or o.type == 'ARMATURE' or o.constraints: return False
            o = o.parent
        return True
    buckets = collections.defaultdict(list)
    for o in sc.objects:
        if o.type != 'MESH' or o.hide_render or not chain_static(o) or o.modifiers or len(o.data.materials) > 1: continue
        if any(o.name.startswith(p) for p in ('dA', 'dB', 'dC', 'dP', 'd_')): continue
        m = o.data.materials[0].name if o.data.materials else ''
        buckets[m].append(o)
    nj = 0
    for m, objs in buckets.items():
        if len(objs) < 2: continue
        for o in objs:
            o.data = o.data.copy() if o.data.users > 1 else o.data
        with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs, object=objs[0]):
            bpy.ops.object.join()
        nj += len(objs) - 1
    return nj

def hide_offstage(sc, zmin=-30):
    n = 0
    for o in sc.objects:
        if o.type == 'ARMATURE' and o.matrix_world.translation.z < zmin:
            for c in o.children_recursive:
                c.hide_render = True; n += 1
    return n
