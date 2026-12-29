"""GHOSTMODE HORROR 3D: shared Blender/Cycles toolkit (bpy 5.0.1, CPU, deterministic, seek-safe).
Every episode script imports this. Rules:
- Everything animated is keyframed or uses *simple-expression* drivers (frame, sin, cos) so any frame
  renders identically in any chunk on any machine (GitHub Actions matrix render).
- No randomness without a seed. No network. Native 1080x1920.
"""
import bpy, math, random
from mathutils import Vector, Euler

FPS = 30
D = bpy.data


def T(sec):
    """seconds -> frame number (frame 1 = t 0)"""
    return int(round(sec * FPS)) + 1


# ----------------------------------------------------------------- scene + render
def new_scene(spp=24, res=(1080, 1920), look='AgX - Medium High Contrast', exposure=0.0, bounces=4):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    r = sc.render
    r.engine = 'CYCLES'
    c = sc.cycles
    c.device = 'CPU'
    c.samples = spp
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.02
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = bounces
    c.diffuse_bounces = 2
    c.glossy_bounces = 2
    c.transmission_bounces = 4
    c.volume_bounces = 0
    c.transparent_max_bounces = 8
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.sample_clamp_indirect = 4.0
    c.volume_step_rate = 4.0
    c.volume_max_steps = 256
    c.use_light_tree = True
    r.use_persistent_data = True
    r.resolution_x, r.resolution_y = res
    r.resolution_percentage = 100
    r.fps = FPS
    r.film_transparent = False
    r.filter_size = 1.2
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_depth = '8'
    r.image_settings.compression = 30
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = look
    except TypeError:
        pass
    sc.view_settings.exposure = exposure
    w = D.worlds.new('world')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.004, 0.004, 0.008, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    return sc


def world_color(rgb, strength=1.0):
    n = bpy.context.scene.world.node_tree.nodes['Background']
    n.inputs[0].default_value = tuple(rgb) + (1,)
    n.inputs[1].default_value = strength


# ----------------------------------------------------------------- materials
def _bsdf(m):
    return m.node_tree.nodes['Principled BSDF']


def mat(name, color=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, spec=0.5, emit=None, emit_str=0.0,
        alpha=1.0, sss=0.0, coat=0.0, transmission=0.0, ior=1.45):
    m = D.materials.new(name)
    m.use_nodes = True
    b = _bsdf(m)
    b.inputs['Base Color'].default_value = tuple(color) + (1,)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    b.inputs['IOR'].default_value = ior
    if emit is not None:
        b.inputs['Emission Color'].default_value = tuple(emit) + (1,)
        b.inputs['Emission Strength'].default_value = emit_str
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (1.0, 0.6, 0.45)
        b.inputs['Subsurface Scale'].default_value = 0.05
    if coat:
        b.inputs['Coat Weight'].default_value = coat
    if transmission:
        b.inputs['Transmission Weight'].default_value = transmission
    return m


def _nodes(m):
    return m.node_tree.nodes, m.node_tree.links


def _coord(m, scale=1.0, obj=False):
    n, l = _nodes(m)
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    l.new(tc.outputs['Object' if obj else 'Generated'], mp.inputs['Vector'])
    return mp.outputs['Vector']


def _ramp(m, src, stops):
    n, l = _nodes(m)
    cr = n.new('ShaderNodeValToRGB')
    el = cr.color_ramp.elements
    el[0].position, el[0].color = stops[0][0], tuple(stops[0][1]) + (1,)
    el[1].position, el[1].color = stops[-1][0], tuple(stops[-1][1]) + (1,)
    for p, c in stops[1:-1]:
        e = el.new(p)
        e.color = tuple(c) + (1,)
    l.new(src, cr.inputs['Fac'])
    return cr.outputs['Color']


def _bump(m, height, strength=0.3, dist=0.01):
    n, l = _nodes(m)
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = strength
    bp.inputs['Distance'].default_value = dist
    l.new(height, bp.inputs['Height'])
    l.new(bp.outputs['Normal'], _bsdf(m).inputs['Normal'])


def mat_wood(name, c1=(0.16, 0.08, 0.035), c2=(0.06, 0.028, 0.012), plank=6.0, rough=0.42, axis='X'):
    """floorboards: planks (brick texture) + grain (wave + noise) + gaps + varnish sheen"""
    m = mat(name, c1, rough, coat=0.25)
    n, l = _nodes(m)
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1, 1, 1)
    if axis == 'Y':
        mp.inputs['Rotation'].default_value = (0, 0, math.pi / 2)
    l.new(tc.outputs['Object'], mp.inputs['Vector'])
    br = n.new('ShaderNodeTexBrick')
    br.inputs['Scale'].default_value = plank
    br.inputs['Mortar Size'].default_value = 0.006
    br.inputs['Brick Width'].default_value = 1.6
    br.inputs['Row Height'].default_value = 0.16
    br.offset = 0.37
    br.inputs['Color1'].default_value = (1, 1, 1, 1)
    br.inputs['Color2'].default_value = (0.78, 0.78, 0.78, 1)
    br.inputs['Mortar'].default_value = (0, 0, 0, 1)
    l.new(mp.outputs['Vector'], br.inputs['Vector'])
    wv = n.new('ShaderNodeTexWave')
    wv.inputs['Scale'].default_value = 3.0
    wv.inputs['Distortion'].default_value = 9.0
    wv.inputs['Detail'].default_value = 4.0
    wv.inputs['Detail Scale'].default_value = 2.0
    l.new(mp.outputs['Vector'], wv.inputs['Vector'])
    grain = _ramp(m, wv.outputs['Fac'], [(0.0, c2), (0.55, c1), (1.0, tuple(min(1, x * 1.35) for x in c1))])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    l.new(grain, mix.inputs['A'])
    l.new(br.outputs['Color'], mix.inputs['B'])
    l.new(mix.outputs['Result'], _bsdf(m).inputs['Base Color'])
    rr = n.new('ShaderNodeMapRange')
    rr.inputs['To Min'].default_value = rough * 0.7
    rr.inputs['To Max'].default_value = rough * 1.5
    l.new(wv.outputs['Fac'], rr.inputs['Value'])
    l.new(rr.outputs['Result'], _bsdf(m).inputs['Roughness'])
    _bump(m, br.outputs['Fac'], 0.35, 0.004)
    return m


def mat_wallpaper(name, base=(0.26, 0.17, 0.11), ink=(0.14, 0.08, 0.05), scale=7.0, age=0.6, rough=0.75):
    """damask-like wallpaper: magic/voronoi motif + vertical stripes + water stains + grime near the floor"""
    m = mat(name, base, rough)
    n, l = _nodes(m)
    v = _coord(m, 1.0, obj=True)
    vor = n.new('ShaderNodeTexVoronoi')
    vor.inputs['Scale'].default_value = scale
    vor.feature = 'SMOOTH_F1'
    l.new(v, vor.inputs['Vector'])
    mot = _ramp(m, vor.outputs['Distance'], [(0.0, ink), (0.18, ink), (0.24, base), (1.0, base)])
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(v, sep.inputs['Vector'])
    st = n.new('ShaderNodeMath')
    st.operation = 'SINE'
    mul = n.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = scale * 2.6
    l.new(sep.outputs['X'], mul.inputs[0])
    l.new(mul.outputs[0], st.inputs[0])
    stripe = n.new('ShaderNodeMix')
    stripe.data_type = 'RGBA'
    stripe.blend_type = 'MULTIPLY'
    stripe.inputs['Factor'].default_value = 0.12
    l.new(mot, stripe.inputs['A'])
    l.new(st.outputs[0], stripe.inputs['B'])
    noi = n.new('ShaderNodeTexNoise')
    noi.inputs['Scale'].default_value = 1.6
    noi.inputs['Detail'].default_value = 8.0
    l.new(v, noi.inputs['Vector'])
    stain = _ramp(m, noi.outputs['Fac'], [(0.35, (1, 1, 1)), (0.62, (0.72, 0.66, 0.55))])
    dirty = n.new('ShaderNodeMix')
    dirty.data_type = 'RGBA'
    dirty.blend_type = 'MULTIPLY'
    dirty.inputs['Factor'].default_value = age
    l.new(stripe.outputs['Result'], dirty.inputs['A'])
    l.new(stain, dirty.inputs['B'])
    l.new(dirty.outputs['Result'], _bsdf(m).inputs['Base Color'])
    _bump(m, vor.outputs['Distance'], 0.08, 0.002)
    return m


def mat_plaster(name, color=(0.5, 0.48, 0.44), rough=0.85, grime=0.5, scale=4.0):
    m = mat(name, color, rough)
    n, l = _nodes(m)
    v = _coord(m, 1.0, obj=True)
    noi = n.new('ShaderNodeTexNoise')
    noi.inputs['Scale'].default_value = scale
    noi.inputs['Detail'].default_value = 12.0
    noi.inputs['Roughness'].default_value = 0.62
    l.new(v, noi.inputs['Vector'])
    c = _ramp(m, noi.outputs['Fac'], [(0.3, tuple(x * (1 - grime * 0.55) for x in color)), (0.7, color)])
    l.new(c, _bsdf(m).inputs['Base Color'])
    _bump(m, noi.outputs['Fac'], 0.12, 0.003)
    return m


def mat_carpet(name, color=(0.18, 0.04, 0.05), scale=380.0):
    m = mat(name, color, 0.95, spec=0.2)
    n, l = _nodes(m)
    v = _coord(m, 1.0, obj=True)
    noi = n.new('ShaderNodeTexNoise')
    noi.inputs['Scale'].default_value = scale
    noi.inputs['Detail'].default_value = 2
    l.new(v, noi.inputs['Vector'])
    big = n.new('ShaderNodeTexNoise')
    big.inputs['Scale'].default_value = 2.5
    l.new(v, big.inputs['Vector'])
    c = _ramp(m, big.outputs['Fac'], [(0.3, tuple(x * 0.55 for x in color)), (0.7, color)])
    l.new(c, _bsdf(m).inputs['Base Color'])
    _bump(m, noi.outputs['Fac'], 0.5, 0.002)
    return m


def mat_glass(name, tint=(0.9, 0.95, 1.0), rough=0.02):
    return mat(name, tint, rough, transmission=1.0, ior=1.5, spec=0.6)


def mat_image(name, path, rough=0.35, emit=0.0, coat=0.5):
    """an image on a plane (photographs, TV screens). emit>0 makes it glow (screens)."""
    m = mat(name, (1, 1, 1), rough, coat=coat)
    n, l = _nodes(m)
    tx = n.new('ShaderNodeTexImage')
    tx.image = D.images.load(path, check_existing=True)
    tx.interpolation = 'Cubic'
    tx.extension = 'CLIP'
    l.new(tx.outputs['Color'], _bsdf(m).inputs['Base Color'])
    if emit:
        l.new(tx.outputs['Color'], _bsdf(m).inputs['Emission Color'])
        _bsdf(m).inputs['Emission Strength'].default_value = emit
    return m


def mat_emit(name, color, strength):
    m = D.materials.new(name)
    m.use_nodes = True
    n, l = _nodes(m)
    for x in list(n):
        if x.type != 'OUTPUT_MATERIAL':
            n.remove(x)
    e = n.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = tuple(color) + (1,)
    e.inputs['Strength'].default_value = strength
    l.new(e.outputs[0], n['Material Output'].inputs['Surface'])
    return m


def key_emit(m, frame, strength):
    """keyframe an emission material's strength (for lamps clicking on/off)"""
    n = m.node_tree.nodes
    s = n.get('Emission')
    sock = s.inputs['Strength'] if s else _bsdf(m).inputs['Emission Strength']
    sock.default_value = strength
    sock.keyframe_insert('default_value', frame=frame)
    _const(m.node_tree.animation_data)


# ----------------------------------------------------------------- geometry
def link(o, coll=None):
    (coll or bpy.context.scene.collection).objects.link(o)
    return o


def _obj(name, bm, loc=(0, 0, 0), rot=(0, 0, 0), smooth=False):
    """bmesh -> new object linked to the scene collection (data API only: no bpy.ops, no view-layer
    updates, so building stays fast in big scenes)"""
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.shade_smooth()
    o = D.objects.new(name, me)
    link(o)
    o.location = loc
    o.rotation_euler = rot
    return o


def _bm(uv=True):
    import bmesh
    bm = bmesh.new()
    if uv:
        bm.loops.layers.uv.new('UVMap')
    return bm


def cube(name, loc, size, m=None, bevel=0.0, rot=(0, 0, 0)):
    """size = full dimensions (x, y, z) in metres"""
    import bmesh
    bm = _bm()
    bmesh.ops.create_cube(bm, size=1.0, calc_uvs=True)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    o = _obj(name, bm, loc, rot)
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL')
        b.width = bevel
        b.segments = 3
        b.limit_method = 'ANGLE'
    if m:
        o.data.materials.append(m)
    return o


def cyl(name, loc, r, h, m=None, verts=32, rot=(0, 0, 0), smooth=True):
    import bmesh
    bm = _bm()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts, radius1=r, radius2=r, depth=h, calc_uvs=True)
    o = _obj(name, bm, loc, rot, smooth)
    if smooth:   # keep the caps flat-looking: auto smooth by angle is not needed for small props
        pass
    if m:
        o.data.materials.append(m)
    return o


def sphere(name, loc, r, m=None, scale=(1, 1, 1), seg=32):
    import bmesh
    bm = _bm()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(3, seg // 2), radius=r, calc_uvs=True)
    o = _obj(name, bm, loc, (0, 0, 0), True)
    o.scale = scale
    if m:
        o.data.materials.append(m)
    return o


def icosphere(name, loc, r, m=None, sub=3):
    import bmesh
    bm = _bm()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r, calc_uvs=True)
    o = _obj(name, bm, loc, (0, 0, 0), True)
    if m:
        o.data.materials.append(m)
    return o


def plane(name, loc, size, m=None, rot=(0, 0, 0)):
    bm = _bm()
    uvl = bm.loops.layers.uv.active
    w, h = size[0] / 2, size[1] / 2
    vs = [bm.verts.new(c) for c in ((-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0))]
    f = bm.faces.new(vs)
    for lp, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp[uvl].uv = uv
    o = _obj(name, bm, loc, rot)
    if m:
        o.data.materials.append(m)
    return o


def grid(name, loc, size, xs, ys, m=None, rot=(0, 0, 0)):
    """a subdivided plane (size = full width/height) with 0..1 UVs"""
    bm = _bm()
    uvl = bm.loops.layers.uv.active
    V = [[bm.verts.new(((i / xs - 0.5) * size[0], (j / ys - 0.5) * size[1], 0)) for i in range(xs + 1)] for j in range(ys + 1)]
    for j in range(ys):
        for i in range(xs):
            f = bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
            for lp, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                lp[uvl].uv = (a / xs, b / ys)
    o = _obj(name, bm, loc, rot)
    if m:
        o.data.materials.append(m)
    return o


def frame_picture(name, loc, w, h, img_mat, frame_mat, depth=0.03, border=0.035, facing='+Y', rot_z=None, tilt=0.0):
    """a framed photo hung on a wall. facing = the direction the picture faces."""
    rz = {'+Y': math.pi, '-Y': 0.0, '+X': math.pi / 2, '-X': -math.pi / 2}[facing] if rot_z is None else rot_z
    root = D.objects.new(name, None)
    link(root)
    root.location = loc
    root.rotation_euler = (0, tilt, rz)
    fr = cube(name + '_fr', (0, 0, 0), (w + border * 2, depth, h + border * 2), frame_mat, bevel=0.006)
    fr.parent = root
    mat_ = cube(name + '_mat', (0, -depth / 2 - 0.0005, 0), (w + border * 0.6, 0.001, h + border * 0.6),
                mat('passe_' + name, (0.82, 0.78, 0.7), 0.8))
    mat_.parent = root
    pic = plane(name + '_pic', (0, -depth / 2 - 0.0015, 0), (w, h), img_mat, rot=(math.pi / 2, 0, 0))
    pic.parent = root
    gl = plane(name + '_gl', (0, -depth / 2 - 0.004, 0), (w + border, h + border), mat_glass('gl_' + name), rot=(math.pi / 2, 0, 0))
    gl.parent = root
    gl.visible_shadow = False
    return root


# ----------------------------------------------------------------- lights + atmosphere
def light(kind, name, loc, energy, color=(1, 1, 1), size=0.1, rot=(0, 0, 0), spot=60, blend=0.4, shadow_soft=None):
    ld = D.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind in ('POINT', 'SPOT'):
        ld.shadow_soft_size = size if shadow_soft is None else shadow_soft
    if kind == 'SPOT':
        ld.spot_size = math.radians(spot)
        ld.spot_blend = blend
    if kind == 'AREA':
        ld.size = size
    o = D.objects.new(name, ld)
    o.location = loc
    o.rotation_euler = rot
    link(o)
    return o


def point_at(o, target):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def fog_box(name, center, size, density=0.02, color=(0.8, 0.85, 1.0), anisotropy=0.3, noise=0.0, noise_scale=1.5):
    """a local volume (cheaper than a world volume): light shafts, haze. noise>0 = drifting wisps"""
    o = cube(name, center, size)
    o.visible_shadow = False
    m = D.materials.new(name)
    m.use_nodes = True
    n, l = _nodes(m)
    n.remove(_bsdf(m))
    v = n.new('ShaderNodeVolumePrincipled')
    v.inputs['Color'].default_value = tuple(color) + (1,)
    v.inputs['Density'].default_value = density
    v.inputs['Anisotropy'].default_value = anisotropy
    l.new(v.outputs[0], n['Material Output'].inputs['Volume'])
    if noise:
        tc = n.new('ShaderNodeTexCoord')
        mp = n.new('ShaderNodeMapping')
        l.new(tc.outputs['Object'], mp.inputs['Vector'])
        nz = n.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = noise_scale
        nz.inputs['Detail'].default_value = 3
        l.new(mp.outputs['Vector'], nz.inputs['Vector'])
        mr = n.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = 0.4
        mr.inputs['From Max'].default_value = 0.7
        mr.inputs['To Min'].default_value = density * (1 - noise)
        mr.inputs['To Max'].default_value = density * (1 + noise)
        l.new(nz.outputs['Fac'], mr.inputs['Value'])
        l.new(mr.outputs['Result'], v.inputs['Density'])
        # wisps drift: a driver on the mapping location (simple expression -> seek-safe)
        for i, k in enumerate((0.004, 0.0025, 0.0015)):
            fc = mp.inputs['Location'].driver_add('default_value', i)
            fc.driver.type = 'SCRIPTED'
            fc.driver.expression = 'frame*%g' % k
    o.data.materials.append(m)
    return o


def dust(name, center, size, count=160, seed=7, r=0.0011, drift=0.002, bright=0.12, color=(1.0, 0.9, 0.78)):
    """floating dust motes caught in the light: tiny emissive specks driven by sin(frame) (seek-safe)"""
    rng = random.Random(seed)
    m = mat(name, color, 0.55, emit=color, emit_str=bright, transmission=0.3)   # catches light; barely glows
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r)
    proto = bpy.context.object
    proto.name = name + '_proto'
    proto.data.materials.append(m)
    root = D.objects.new(name, None)
    link(root)
    for i in range(count):
        o = D.objects.new('%s_%d' % (name, i), proto.data)
        link(o)
        o.parent = root
        bx = center[0] + (rng.random() - 0.5) * size[0]
        by = center[1] + (rng.random() - 0.5) * size[1]
        bz = center[2] + (rng.random() - 0.5) * size[2]
        ph = rng.random() * 6.283
        sp = 0.01 + rng.random() * 0.02
        o.scale = [0.5 + rng.random()] * 3
        for ax, base, amp in ((0, bx, 0.06), (1, by, 0.05), (2, bz, 0.08)):
            fc = o.driver_add('location', ax)
            fc.driver.type = 'SCRIPTED'
            fc.driver.expression = '%.4f+%.3f*sin(frame*%.4f+%.3f)%s' % (base, amp, sp * (1 + ax * 0.3), ph + ax,
                                                                     ('-frame*%.5f' % drift) if ax == 2 else '')
        o.visible_shadow = False
    proto.hide_render = True
    proto.hide_viewport = True
    return root


# ----------------------------------------------------------------- animation helpers
def _const(ad):
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT'


def _fcurves(action):
    """bpy 5.0 layered actions: fcurves live in channelbags"""
    try:
        return list(action.fcurves)
    except AttributeError:
        out = []
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out.extend(cb.fcurves)
        return out


def key(o, path, frame, value, interp='BEZIER', ease='AUTO', index=-1):
    setattr(o, path, value) if index < 0 else getattr(o, path).__setitem__(index, value)
    o.keyframe_insert(path, frame=frame, index=index)
    for fc in _fcurves(o.animation_data.action):
        if fc.data_path == path:
            for k in fc.keyframe_points:
                if abs(k.co[0] - frame) < 0.5:
                    k.interpolation = interp
                    k.easing = ease


def key_hide(o, frame, hidden):
    o.hide_render = hidden
    o.keyframe_insert('hide_render', frame=frame)
    o.hide_viewport = hidden
    o.keyframe_insert('hide_viewport', frame=frame)


def key_energy(lt, frame, energy, interp='CONSTANT'):
    lt.data.energy = energy
    lt.data.keyframe_insert('energy', frame=frame)
    for fc in _fcurves(lt.data.animation_data.action):
        for k in fc.keyframe_points:
            if abs(k.co[0] - frame) < 0.5:
                k.interpolation = interp


# ----------------------------------------------------------------- camera
class Cam:
    """one camera, many shots. shot(t0, t1, from, to, look_from, look_to, lens) keyframes a move;
    handheld noise is a sin-sum driver on a child rotation (seek-safe)."""

    def __init__(self, lens=28, sensor=36, dof=None, fstop=2.8, shake=0.0):
        cd = D.cameras.new('cam')
        cd.lens = lens
        cd.sensor_width = sensor
        cd.clip_start = 0.02
        cd.clip_end = 400
        self.rig = D.objects.new('camRig', None)
        link(self.rig)
        self.o = D.objects.new('cam', cd)
        link(self.o)
        self.o.parent = self.rig
        bpy.context.scene.camera = self.o
        self.target = D.objects.new('camTarget', None)
        link(self.target)
        tr = self.rig.constraints.new('TRACK_TO')
        tr.target = self.target
        tr.track_axis = 'TRACK_NEGATIVE_Z'
        tr.up_axis = 'UP_Y'
        if dof:
            cd.dof.use_dof = True
            cd.dof.focus_object = self.target
            cd.dof.aperture_fstop = fstop
        self.set_shake(shake)

    def set_shake(self, amp, speed=1.0):
        """handheld: rotation noise on the camera inside the tracked rig"""
        for i, (a, b, c) in enumerate(((0.9, 1.7, 2.9), (1.3, 2.3, 3.7), (0.7, 1.1, 2.1))):
            try:
                self.o.driver_remove('rotation_euler', i)
            except TypeError:
                pass
            if amp <= 0:
                continue
            fc = self.o.driver_add('rotation_euler', i)
            fc.driver.type = 'SCRIPTED'
            k = amp * (0.35 if i == 2 else 1.0)
            fc.driver.expression = ('%g*(sin(frame*%g)*0.5+sin(frame*%g+1.3)*0.3+sin(frame*%g+2.1)*0.2)'
                                    % (k, 0.031 * a * speed, 0.047 * b * speed, 0.083 * c * speed))

    def at(self, frame, pos, look, lens=None, interp='BEZIER', roll=None):
        key(self.rig, 'location', frame, Vector(pos), interp)
        key(self.target, 'location', frame, Vector(look), interp)
        if lens is not None:
            self.o.data.lens = lens
            self.o.data.keyframe_insert('lens', frame=frame)
        if roll is not None:
            key(self.o, 'delta_rotation_euler', frame, Euler((0, 0, math.radians(roll))), interp)

    def cut(self, frame, pos, look, lens=None, roll=None):
        """hard cut: constant key on the previous frame then the new framing"""
        self.at(frame, pos, look, lens, 'BEZIER', roll)
        for o in (self.rig, self.target):
            for fc in _fcurves(o.animation_data.action):
                for k in fc.keyframe_points:
                    pass
        # make the frame before hold its value (constant into the cut)
        for o in (self.rig, self.target):
            for fc in _fcurves(o.animation_data.action):
                pts = sorted(fc.keyframe_points, key=lambda k: k.co[0])
                for i, k in enumerate(pts):
                    if i + 1 < len(pts) and abs(pts[i + 1].co[0] - frame) < 0.5:
                        k.interpolation = 'CONSTANT' if k.co[0] == frame - 1 else k.interpolation

    def shot(self, f0, f1, p0, p1, l0, l1, lens0=None, lens1=None, roll0=None, roll1=None, ease='EASE_IN_OUT'):
        """a hard cut at f0 into a move that ends at f1"""
        self.hold(f0 - 1)
        self.at(f0, p0, l0, lens0, 'BEZIER', roll0)
        self.at(f1, p1, l1, lens1 if lens1 is not None else lens0, 'BEZIER', roll1 if roll1 is not None else roll0)
        for o in (self.rig, self.target, self.o):
            if o.animation_data and o.animation_data.action:
                for fc in _fcurves(o.animation_data.action):
                    for k in fc.keyframe_points:
                        if abs(k.co[0] - f0) < 0.5 or abs(k.co[0] - f1) < 0.5:
                            k.interpolation = 'BEZIER'
                            k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'

    def hold(self, frame):
        """insert a CONSTANT key at `frame` so the previous shot doesn't drift into the next one"""
        for o, path in ((self.rig, 'location'), (self.target, 'location'), (self.o, 'delta_rotation_euler')):
            if o.animation_data and o.animation_data.action:
                for fc in _fcurves(o.animation_data.action):
                    if fc.data_path == path:
                        v = fc.evaluate(frame)
                        fc.keyframe_points.insert(frame, v, options={'FAST'})
                        for k in fc.keyframe_points:
                            if abs(k.co[0] - frame) < 0.5:
                                k.interpolation = 'CONSTANT'
        if self.o.data.animation_data and self.o.data.animation_data.action:
            for fc in _fcurves(self.o.data.animation_data.action):
                v = fc.evaluate(frame)
                fc.keyframe_points.insert(frame, v, options={'FAST'})
                for k in fc.keyframe_points:
                    if abs(k.co[0] - frame) < 0.5:
                        k.interpolation = 'CONSTANT'


# ----------------------------------------------------------------- characters
def skin_body(name, verts, edges, radii, m, subd=2, loc=(0, 0, 0)):
    """organic body from a vertex skeleton: Skin modifier + Subdivision (smooth, sculpted look)"""
    me = D.meshes.new(name)
    me.from_pydata(verts, edges, [])
    o = D.objects.new(name, me)
    link(o)
    o.location = loc
    sk = o.modifiers.new('skin', 'SKIN')
    sk.use_smooth_shade = True
    sk.branch_smoothing = 0.6
    for i, rr in enumerate(radii):
        o.data.skin_vertices[0].data[i].radius = rr if isinstance(rr, (tuple, list)) else (rr, rr)
    o.data.skin_vertices[0].data[0].use_root = True
    sd = o.modifiers.new('subd', 'SUBSURF')
    sd.levels = subd
    sd.render_levels = subd
    o.data.materials.append(m)
    return o


def figure(name, loc, height=1.75, m_body=None, m_head=None, build=1.0, tall=1.0, arms_down=True, head_tilt=0.0, faceless=True, m_pants=None):
    """a human figure (coat-like body, long arms) for horror staging: neighbours, the Visitor, people in photos.
    height in metres; tall>1 stretches limbs and neck (uncanny). Returns the root empty; children: body, head."""
    h = height
    s = h / 1.75
    root = D.objects.new(name, None)
    link(root)
    root.location = loc
    w = 0.19 * build * s
    leg = 0.86 * s * tall
    verts = [
        (0, 0, leg),                                   # 0 hips (root)
        (-0.1 * s, 0, leg * 0.52), (-0.1 * s, 0.01, 0.06 * s),   # 1-2 left knee, ankle
        (0.1 * s, 0, leg * 0.52), (0.1 * s, 0.01, 0.06 * s),     # 3-4 right
        (0, 0, leg + 0.28 * s * tall),                 # 5 chest
        (0, 0, leg + 0.52 * s * tall),                 # 6 neck base
        (-w * 1.15, 0, leg + 0.48 * s * tall),         # 7 l shoulder
        (w * 1.15, 0, leg + 0.48 * s * tall),          # 8 r shoulder
        (-w * 1.4, 0.02, leg + 0.2 * s * tall), (-w * 1.45, 0.03, leg - 0.1 * s * tall * (1.3 if tall > 1.1 else 1)),  # 9-10 l elbow, wrist
        (w * 1.4, 0.02, leg + 0.2 * s * tall), (w * 1.45, 0.03, leg - 0.1 * s * tall * (1.3 if tall > 1.1 else 1)),    # 11-12
        (0, -0.07 * s, 0.03 * s), (0, -0.07 * s, 0.03 * s),  # placeholders replaced below
    ]
    verts = verts[:13]
    verts += [(-0.1 * s, -0.1 * s, 0.03 * s), (0.1 * s, -0.1 * s, 0.03 * s)]  # 13-14 toes
    edges = [(0, 1), (1, 2), (0, 3), (3, 4), (0, 5), (5, 6), (6, 7), (6, 8), (7, 9), (9, 10), (8, 11), (11, 12), (2, 13), (4, 14)]
    radii = [(0.17 * s * build, 0.12 * s), (0.075 * s, 0.075 * s), (0.05 * s, 0.05 * s), (0.075 * s, 0.075 * s), (0.05 * s, 0.05 * s),
             (0.2 * s * build, 0.13 * s), (0.065 * s, 0.065 * s), (0.07 * s, 0.07 * s), (0.07 * s, 0.07 * s),
             (0.05 * s, 0.05 * s), (0.04 * s, 0.04 * s), (0.05 * s, 0.05 * s), (0.04 * s, 0.04 * s), (0.045 * s, 0.03 * s), (0.045 * s, 0.03 * s)]
    m_body = m_body or mat(name + '_coat', (0.03, 0.03, 0.035), 0.8)
    if m_pants is None:
        b = skin_body(name + '_body', verts, edges, radii, m_body)
        b.parent = root
    else:   # shirt/coat (torso + arms) and trousers (legs) as separate meshes = readable clothing
        up = [0, 5, 6, 7, 8, 9, 10, 11, 12]
        lo = [0, 1, 2, 3, 4, 13, 14]
        for part, idx, mm in (('_top', up, m_body), ('_legs', lo, m_pants)):
            remap = {v: i for i, v in enumerate(idx)}
            ev = [(remap[a_], remap[b_]) for a_, b_ in edges if a_ in remap and b_ in remap]
            rr = [radii[i] for i in idx]
            if part == '_legs':
                rr[0] = (rr[0][0] * 0.95, rr[0][1] * 0.95)
            o_ = skin_body(name + part, [verts[i] for i in idx], ev, rr, mm)
            o_.parent = root
        b = bpy.data.objects[name + '_top']
        shoe = mat(name + '_shoe', (0.03, 0.025, 0.02), 0.35, coat=0.5)
        for sx in (-1, 1):
            sh = sphere(name + '_shoe%d' % sx, (sx * 0.1 * s, -0.04 * s, 0.035 * s), 0.06 * s, shoe, scale=(0.75, 1.5, 0.55))
            sh.parent = root
    skin_m = m_head or mat(name + '_skin', (0.55, 0.5, 0.47), 0.55, sss=0.15)
    for sx, vi in ((-1, 10), (1, 12)):   # hands: long fingers for the Visitor (tall>1.1), normal otherwise
        wx, wy, wz = verts[vi]
        L = (0.11 if tall > 1.1 else 0.07) * s
        hnd = sphere(name + '_hand%d' % sx, (wx, wy, wz - L * 0.45), 0.032 * s, skin_m, scale=(0.75, 0.45, L / (0.032 * s) * 0.6))
        hnd.parent = root
    neck_top = leg + (0.52 + 0.1 * tall) * s * tall
    hd = sphere(name + '_head', (0, 0, neck_top + 0.11 * s), 0.11 * s, m_head or mat(name + '_skin', (0.55, 0.5, 0.47), 0.55, sss=0.15),
                scale=(0.9, 0.95, 1.18 if faceless else 1.08))
    hd.parent = root
    hd.rotation_euler = (0, head_tilt, 0)
    nk = cyl(name + '_neck', (0, 0, (leg + 0.52 * s * tall + neck_top) / 2 + 0.02), 0.045 * s, neck_top - leg - 0.52 * s * tall + 0.08,
             m_head or hd.data.materials[0])
    nk.parent = root
    root['head'] = hd.name
    root['body'] = b.name
    return root


def ghost_mascot(name, loc, height=0.3, glow=0.0, rot_z=0.0, eye_scale=1.0, m_sheet=None):
    """Ghostmode mascot, refined in 3D: soft sheet body with a wavy hem, glossy black eyes with glints, pink blush.
    Same identity as the 2D mascot (white body, huge dark eyes, blush). glow>0 = it emits (nightlight)."""
    s = height / 0.3
    root = D.objects.new(name, None)
    link(root)
    root.location = loc
    root.rotation_euler = (0, 0, rot_z)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.1 * s, location=(0, 0, 0.18 * s))
    b = bpy.context.object
    b.name = name + '_sheet'
    me = b.data
    for v in me.vertices:
        x, y, z = v.co
        if z < 0:   # extend the lower hemisphere into a skirt with a scalloped hem
            ang = math.atan2(y, x)
            t = min(1.0, -z / (0.1 * s))
            rad = math.hypot(x, y)
            flare = 1.0 + 0.32 * t
            hem = -0.17 * s * t - 0.012 * s * math.sin(ang * 7) * t
            v.co = (x * flare if rad > 1e-6 else x, y * flare if rad > 1e-6 else y, hem)
    bpy.ops.object.shade_smooth()
    sd = b.modifiers.new('subd', 'SUBSURF')
    sd.levels = 1
    sd.render_levels = 2
    msh = m_sheet or mat(name + '_white', (0.92, 0.94, 1.0), 0.45, sss=0.35, emit=(0.8, 0.9, 1.0), emit_str=glow)
    b.data.materials.append(msh)
    b.parent = root
    eye = mat(name + '_eye', (0.005, 0.005, 0.01), 0.08, coat=1.0)
    glint = mat_emit(name + '_glint', (1, 1, 1), 6.0)
    blush = mat(name + '_blush', (1.0, 0.32, 0.42), 0.6, emit=(1.0, 0.3, 0.4), emit_str=0.15 + glow * 0.2)
    for sx in (-1, 1):
        e = sphere(name + '_eye%d' % sx, (sx * 0.035 * s, -0.088 * s, 0.2 * s), 0.024 * s * eye_scale, eye, scale=(0.85, 0.5, 1.25))
        e.parent = root
        g = sphere(name + '_gl%d' % sx, (sx * 0.035 * s + 0.007 * s, -0.1 * s, 0.215 * s), 0.0055 * s * eye_scale, glint)
        g.parent = root
        bl = sphere(name + '_bl%d' % sx, (sx * 0.062 * s, -0.08 * s, 0.165 * s), 0.016 * s, blush, scale=(1.2, 0.3, 0.6))
        bl.parent = root
    return root


# ----------------------------------------------------------------- render entry
def render_range(f0, f1, outdir, step=1):
    """render frames f0..f1 inclusive to outdir/f_####.png (chunk-safe: same result in any chunk)"""
    import os
    os.makedirs(outdir, exist_ok=True)
    sc = bpy.context.scene
    for f in range(f0, f1 + 1, step):
        p = os.path.join(outdir, 'f_%04d.png' % f)
        if os.path.exists(p):
            continue
        sc.frame_set(f)
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)


def cli():
    """--start N --end N --out DIR --spp N --pct N --step N --stills t1,t2 (seconds)"""
    import sys
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    o = {'start': None, 'end': None, 'out': 'frames', 'spp': None, 'pct': 100, 'step': 1, 'stills': None}
    for i in range(0, len(a), 2):
        k = a[i].lstrip('-')
        o[k] = a[i + 1]
    for k in ('start', 'end', 'spp', 'pct', 'step'):
        if o[k] is not None:
            o[k] = int(o[k])
    return o


def run(o, end_frame):
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, end_frame
    if o['spp']:
        sc.cycles.samples = o['spp']
    sc.render.resolution_percentage = o['pct']
    import os as _os
    for kv in _os.environ.get('HZ_SET', '').split(';'):      # profiling overrides, e.g. HZ_SET="cycles.samples=16;render.use_motion_blur=False"
        if '=' in kv:
            path, val = kv.split('=', 1); ob = sc
            *pp, last = path.strip().split('.')
            for x in pp:
                ob = getattr(ob, x)
            setattr(ob, last, eval(val))
    if o['stills']:
        import os
        os.makedirs(o['out'], exist_ok=True)
        for t in o['stills'].split(','):
            f = T(float(t))
            sc.frame_set(f)
            sc.render.filepath = os.path.join(o['out'], 'still_%06.2f.png' % float(t))
            bpy.ops.render.render(write_still=True)
        return
    render_range(o['start'] or 1, o['end'] or end_frame, o['out'], o['step'])


def uncanny_head(name, loc, r=0.13, m=None, smile=1.0, sockets=1.0, elong=1.2):
    """the Visitor's head: an almost-human face sculpted analytically on a dense sphere (deterministic).
    Deep empty eye sockets, a faint nose ridge, high cheekbones, a closed smile that is too wide.
    Face points -Y. Vertex colour 'cav' darkens the cavities (multiply it into the skin colour)."""
    import bmesh
    me = D.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=160, v_segments=96, radius=1.0)
    g = lambda d2, s: math.exp(-d2 / (2 * s * s))
    cav = []
    for v in bm.verts:
        x, y, z = v.co
        d = 0.0
        c = 0.0
        if y < 0.15:
            front = min(1.0, max(0.0, (0.15 - y) / 0.5))
            for sx in (-1, 1):
                s_ = g((x - sx * 0.34) ** 2 + (z - 0.12) ** 2, 0.12)
                d -= 0.16 * sockets * s_
                c += s_ * sockets
                d += 0.035 * g((x - sx * 0.42) ** 2 + (z + 0.1) ** 2, 0.1)      # cheekbones
            d += 0.03 * g((z - 0.27) ** 2, 0.05) * (1 if abs(x) < 0.55 else 0)  # brow ridge
            d += 0.075 * g(x * x / 0.6, 0.06) * (1.0 if -0.2 < z < 0.12 else 0.0) * (1 - (0.12 - z) * 0.8) * 1.0  # nose ridge
            mz = -0.38 + 0.14 * smile * x * x                                  # the smile curves up at the corners
            mouth = g((z - mz) ** 2, 0.016) * (1.0 if abs(x) < 0.58 * (0.8 + 0.2 * smile) else 0.0)
            d -= 0.03 * mouth
            c += mouth * 0.8
            d += 0.03 * g(x * x + (z + 0.62) ** 2, 0.12)                       # chin
            d *= front
            c *= front
        sx_ = 1.0 - (0.12 * (-z) if z < 0 else 0.0)                              # narrow jaw
        v.co = ((1 + d) * x * sx_, (1 + d) * y, (1 + d) * z * elong)
        cav.append(min(1.0, c))
    bm.to_mesh(me)
    bm.free()
    col = me.color_attributes.new('cav', 'FLOAT_COLOR', 'POINT')
    for i, cv in enumerate(cav):
        k = 1.0 - 0.92 * cv
        col.data[i].color = (k, k, k, 1)
    for p in me.polygons:
        p.use_smooth = True
    o = D.objects.new(name, me)
    link(o)
    o.location = loc
    o.scale = (r, r, r)
    if m is None:
        m = mat(name + '_skin', (0.52, 0.5, 0.49), 0.5, sss=0.25)
    n, l = _nodes(m)
    at = n.new('ShaderNodeVertexColor')
    at.layer_name = 'cav'
    mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1.0
    bc = _bsdf(m).inputs['Base Color']
    if bc.links:
        l.new(bc.links[0].from_socket, mix.inputs['A'])
    else:
        mix.inputs['A'].default_value = bc.default_value
    l.new(at.outputs['Color'], mix.inputs['B'])
    l.new(mix.outputs['Result'], bc)
    o.data.materials.append(m)
    return o
