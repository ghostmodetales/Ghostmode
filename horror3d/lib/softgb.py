"""Load the SoftGB 'Roblox Starter Rigs' Blocky R6 rig and dress it with OUR art (owner brief 2026-12-30).

Licence (SoftGB, read 2026-12-30): free, personal + commercial use allowed; redistributing the rigs, even modified, is
PROHIBITED. So the .blend never enters this public repo or its releases: it is read from SOFTGB_DIR at build time.
Not used from the pack: the add-on script (not installed or run) and the 'Roblox HD Faces' (recreations of
platform-owned faces; our own classic-style decals from itt/softgb/paint.py are used instead).

  a = softgb.spawn('lily', 'kid', tex_dir, loc=(0, 0, 0), rot_z=0, stud=0.254, face='neutral')
"""
import os, math
import bpy
import gamehair

D = bpy.data
RIG_DIR = os.environ.get('SOFTGB_DIR', '/home/user/softgb_private/in/Roblox Starter Rigs v1.2/Roblox Starter Rigs/Rigs')
RIG = os.path.join(RIG_DIR, 'Starter_Blocky_Rig.blend')
# RIG=block, or no SoftGB pack on this machine: use lib/blockrig.py, our own R6 body with the same interface
BLOCK = os.environ.get('RIG') == 'block' or not os.path.isfile(RIG)
print('RIG=%s' % ('block (lib/blockrig.py, ours)' if BLOCK else 'softgb'), flush=True)

HAIR = {'kid': ('bob', (0.2, 0.1, 0.05), (0.85, 0.08, 0.1)),
        'mom': ('bun', (0.16, 0.07, 0.035), (0.6, 0.12, 0.14)),
        'pell': ('ring', (0.55, 0.55, 0.56), None),
        'theo': ('short', (0.26, 0.14, 0.06), None),           # v6: Lily's brother (6)
        'rman': ('short', (0.08, 0.06, 0.05), None),           # background residents
        'rwoman': ('bob', (0.62, 0.38, 0.14), (0.95, 0.75, 0.15)),
        'rboy': ('short', (0.55, 0.3, 0.1), None),
        'rgirl': ('bob', (0.05, 0.04, 0.04), (0.95, 0.35, 0.55)),
        'rgran': ('bun', (0.62, 0.6, 0.62), (0.4, 0.3, 0.7)),
        'dad': ('short', (0.12, 0.07, 0.04), None),
        'guest': ('short', (0.03, 0.03, 0.035), None)}          # v9 the Guest: slicked black hair
STUD = {'kid': 0.254, 'mom': 0.3, 'pell': 0.306, 'theo': 0.2, 'rman': 0.31, 'rwoman': 0.29, 'rboy': 0.23, 'rgirl': 0.25, 'rgran': 0.29, 'dad': 0.335, 'guest': 0.41}          # metres per stud -> heights 1.30 / 1.53 / 1.56 m


def _img(path):
    return D.images.load(path, check_existing=True)


def spawn(name, char, tex_dir, loc=(0, 0, 0), rot_z=0.0, stud=None, face='neutral', coll=None):
    if BLOCK:
        import blockrig                  # our own R6 body (same interface), used when the SoftGB pack is absent
        cc = blockrig.build()
    else:
        with D.libraries.load(RIG, link=False) as (src, dst):
            dst.collections = ['Starter Blocky Rig']
        cc = dst.collections[0]
    cc.name = name
    (coll or bpy.context.scene.collection).children.link(cc)
    arm = [o for o in cc.objects if o.type == 'ARMATURE'][0]; arm.name = name + '_rig'
    m0 = None
    for o in list(cc.objects):
        if o.type != 'MESH':
            continue
        base = o.name.split('.')[0]; o.name = name + '_' + base
        if base in ('Man Head', 'Woman Head'):
            o.hide_render = True; o.hide_viewport = True
        for md in o.modifiers:
            if md.type == 'SUBSURF':
                md.levels = 1; md.render_levels = 2
        if o.data.materials and o.data.materials[0]:
            m0 = m0 or o.data.materials[0]
    m = m0.copy(); m.name = name + '_mat'
    nt = m.node_tree
    nt.nodes['Image Texture'].image = _img(os.path.join(tex_dir, '%s_body.png' % char))
    nt.nodes['Image Texture'].interpolation = 'Cubic'
    nt.nodes['Face Texture'].image = _img(os.path.join(tex_dir, '%s_face_%s.png' % (char, face)))
    b = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    b.inputs['Roughness'].default_value = 0.58                  # clean matte game plastic, no coat / subsurface
    b.inputs['Specular IOR Level'].default_value = 0.32
    for o in cc.objects:
        if o.type == 'MESH':
            for i in range(len(o.data.materials)):
                o.data.materials[i] = m
    head = D.objects[name + '_Head']
    arm.data.pose_position = 'POSE'
    bpy.context.view_layer.update()
    style, col, accent = HAIR[char]
    for h in gamehair.build(name, style, col, cc, seed=len(name), accent=accent):
        h.parent = head
        h.matrix_parent_inverse = head.matrix_world.inverted()
    s = stud or STUD[char]
    arm.scale = (s, s, s); arm.location = loc; arm.rotation_euler = (0, 0, rot_z)
    arm['spawn_loc'] = tuple(loc); arm['spawn_rz'] = rot_z          # read by the fast export's frame-1 key fix
    for pb in arm.pose.bones:
        pb.rotation_mode = 'XYZ'
    a = type('Char', (), {})()
    a.name, a.char, a.rig, a.coll, a.mat, a.head, a.stud = name, char, arm, cc, m, head, s
    a.height = 5.1 * s
    return a


def set_face(a, tex_dir, expr):
    a.mat.node_tree.nodes['Face Texture'].image = _img(os.path.join(tex_dir, '%s_face_%s.png' % (a.char, expr)))


def pose(a, **bones):
    """bones in degrees, e.g. pose(a, **{'Head': (0, 0, 10), 'Upperarm.L': (10, 0, 0)})"""
    for k, (x, y, z) in bones.items():
        pb = a.rig.pose.bones.get(k)
        if pb:
            pb.rotation_euler = (math.radians(x), math.radians(y), math.radians(z))


# ---------------------------------------------------------------- animation helpers (EP02 demo, 2026-12-30)
# Rest pose faces +Y.  Measured bone axes: Upperarm/Upperleg X+ = swing forward; Head X+ = tilt back (look up),
# Head Y = turn (yaw), Head Z = side tilt.  Times are frames.

def faces(a, tex_dir, keys):
    """keys = [(frame, expr), ...]: one image node per expression, switched by CONSTANT-keyed mix factors
    (the material's single Face Texture node can't be keyframed)."""
    nt = a.mat.node_tree
    exprs = []
    for _, e in keys:
        if e not in exprs:
            exprs.append(e)
    base = nt.nodes['Face Texture']; uv = base.inputs['Vector'].links[0].from_socket
    mix = nt.nodes['Mix.001']
    col = base.outputs['Color']; alp = base.outputs['Alpha']
    base.image = _img(os.path.join(tex_dir, '%s_face_%s.png' % (a.char, exprs[0])))
    facs = {}
    for e in exprs[1:]:
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = _img(os.path.join(tex_dir, '%s_face_%s.png' % (a.char, e)))
        im.extension = base.extension; im.interpolation = base.interpolation
        nt.links.new(uv, im.inputs['Vector'])
        mc = nt.nodes.new('ShaderNodeMix'); mc.data_type = 'RGBA'
        nt.links.new(col, mc.inputs[6]); nt.links.new(im.outputs['Color'], mc.inputs[7])
        ma = nt.nodes.new('ShaderNodeMix'); ma.data_type = 'FLOAT'
        nt.links.new(alp, ma.inputs[2]); nt.links.new(im.outputs['Alpha'], ma.inputs[3])
        col, alp = mc.outputs[2], ma.outputs[0]
        facs[e] = (mc, ma)
    nt.links.new(col, mix.inputs[7] if mix.data_type == 'RGBA' else mix.inputs['B'])
    nt.links.new(alp, mix.inputs['Factor'])
    for f, e in keys:
        for k, (mc, ma) in facs.items():
            v = 1.0 if k == e else 0.0
            for n in (mc, ma):
                n.inputs[0].default_value = v
                n.inputs[0].keyframe_insert('default_value', frame=f)
    if nt.animation_data and nt.animation_data.action:
        import hz
        for fc in hz._fcurves(nt.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'


def key(a, f, interp='BEZIER', **bones):
    """keyframe bone rotations (degrees) at frame f"""
    for k, v in bones.items():
        pb = a.rig.pose.bones[k.replace('_', '.')]
        pb.rotation_euler = tuple(math.radians(x) for x in v)
        pb.keyframe_insert('rotation_euler', frame=f)


def place(a, f, loc=None, rot_z=None):
    if loc is not None:
        a.rig.location = loc; a.rig.keyframe_insert('location', frame=f)
    if rot_z is not None:
        a.rig.rotation_euler = (0, 0, rot_z); a.rig.keyframe_insert('rotation_euler', frame=f)


def walk(a, f0, f1, p0, p1, step=9, swing=26, arm=22, bob=0.025):
    """planted-ish walk: root moves linearly p0->p1 (facing the travel direction), legs/arms swing every `step` frames"""
    from mathutils import Vector
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    rz = math.atan2(-d.x, d.y)                      # rest faces +Y
    place(a, f0, p0, rz)
    place(a, f1, p1, rz)
    if a.rig.animation_data and a.rig.animation_data.action:
        import hz
        for fc in hz._fcurves(a.rig.animation_data.action):
            if fc.data_path == 'location':
                for kp in fc.keyframe_points:
                    kp.interpolation = 'LINEAR'
    s = 1
    f = f0
    while f <= f1:
        key(a, f, **{'Upperleg_L': (swing * s, 0, 0), 'Upperleg_R': (-swing * s, 0, 0),
                     'Upperarm_L': (-arm * s, 0, 0), 'Upperarm_R': (arm * s, 0, 0)})
        s = -s; f += step
    key(a, f1 + 6, **{'Upperleg_L': (0, 0, 0), 'Upperleg_R': (0, 0, 0), 'Upperarm_L': (0, 0, 0), 'Upperarm_R': (0, 0, 0)})


def contact_shadow(a, r=None):
    """soft dark disc under the feet (parented to the rig root)"""
    import hz
    r = r or a.stud * 1.5
    m = hz.mat(a.name + '_cshM', (0, 0, 0), 1.0)
    m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
    d = hz.cyl(a.name + '_csh', (0, 0, 0.004), r, 0.002, m, 24)
    nt = m.node_tree; b = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    b.inputs['Alpha'].default_value = 0.45
    d.parent = a.rig; d.matrix_parent_inverse = a.rig.matrix_world.inverted()
    d.location = (0, 0, 0)
    return d
