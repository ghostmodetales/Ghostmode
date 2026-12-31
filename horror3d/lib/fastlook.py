"""Fast game-style EEVEE render config (benchmarked 2026-12-31 on the 4-core cloud box, no GPU: Mesa llvmpipe).

Measured on EP02 street frame 30, 1080x1920:
  Cycles spp14 + adaptive + OIDN + motion blur ... 48-50 s/frame (path tracing = ~96 % of it)
  EEVEE default ............................... ~100 s/frame (raytracing, soft shadows, 36 shadow-casting lights)
  EEVEE lean (1 TAA sample, no raytrace/AO) ... 5.1-6.5 s/frame single, 4.5 s in a sequence
  EEVEE lean + optimise() ..................... 4.0 s/frame in a sequence (CPU-bound on llvmpipe)
The rasteriser cost is geometry x shadow passes, NOT pixels (50 % resolution only saved ~20 %).
"""
import bpy, collections

KEY_SHADOW = ('sun', 'moon', 'slsl', 'sl2sl', 'sl3sl', 'slA_boost', 'kpend', 'kshadowkey', 'pklamp', 'pk_lamp')


def lean_eevee(sc, shadows=True):
    sc.render.engine = 'BLENDER_EEVEE'
    e = sc.eevee
    for k, v in dict(taa_render_samples=1, use_shadows=shadows, use_raytracing=False, use_gtao=False,
                     use_volumetric_shadows=False, shadow_ray_count=1, shadow_step_count=1,
                     shadow_resolution_scale=0.25).items():
        if hasattr(e, k):
            try:
                setattr(e, k, v)
            except Exception:
                pass
    sc.render.use_motion_blur = False          # game look: no motion blur (EEVEE blur = extra full passes)
    sc.render.image_settings.compression = 15  # fast PNG write


def lights_opt(sc, keep=KEY_SHADOW):
    """shadows only on the key lights; window glows, porch lamps, digit glows light without shadow maps
    (each point light = a 6-face shadow cube re-rendered every frame)"""
    n = 0
    for o in sc.objects:
        if o.type == 'LIGHT' and not any(o.name.startswith(k) for k in keep):
            o.data.use_shadow = False; n += 1
    return n


def _animated(o):
    ad = o.animation_data
    return bool(ad and (ad.action or ad.drivers))


def join_static(sc, skip_prefix=()):
    """merge static meshes per material (one draw call instead of hundreds); animated/parented-to-animated,
    modified or multi-material objects are left alone"""
    def chain_static(o):
        while o:
            if _animated(o) or o.type == 'ARMATURE' or o.constraints:
                return False
            o = o.parent
        return True
    buckets = collections.defaultdict(list)
    for o in sc.objects:
        if o.type != 'MESH' or o.hide_render or not chain_static(o) or o.modifiers or len(o.data.materials) > 1:
            continue
        if any(o.name.startswith(p) for p in skip_prefix):
            continue
        buckets[o.data.materials[0].name if o.data.materials else ''].append(o)
    nj = 0
    for objs in buckets.values():
        if len(objs) < 2:
            continue
        for o in objs:
            if o.data.users > 1:
                o.data = o.data.copy()
        with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs, object=objs[0]):
            bpy.ops.object.join()
        nj += len(objs) - 1
    return nj


def optimise(sc, skip_prefix=()):
    return dict(shadows_off=lights_opt(sc), joined=join_static(sc, skip_prefix))


def render_ranges(ranges, outdir):
    """render each (f0, f1) as ONE animation job (shaders compile once); existing frames are skipped natively"""
    import os
    sc = bpy.context.scene; r = sc.render
    os.makedirs(outdir, exist_ok=True)
    r.use_overwrite = False; r.use_placeholder = False
    r.filepath = os.path.join(outdir, 'f_####')
    for f0, f1 in ranges:
        if all(os.path.exists(os.path.join(outdir, 'f_%04d.png' % f)) for f in range(f0, f1 + 1)):
            continue
        sc.frame_start, sc.frame_end = f0, f1
        bpy.ops.render.render(animation=True)
