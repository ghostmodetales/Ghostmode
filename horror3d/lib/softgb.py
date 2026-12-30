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

HAIR = {'kid': ('bob', (0.2, 0.1, 0.05), (0.85, 0.08, 0.1)),
        'mom': ('bun', (0.16, 0.07, 0.035), (0.6, 0.12, 0.14)),
        'pell': ('ring', (0.55, 0.55, 0.56), None)}
STUD = {'kid': 0.254, 'mom': 0.3, 'pell': 0.306}          # metres per stud -> heights 1.30 / 1.53 / 1.56 m


def _img(path):
    return D.images.load(path, check_existing=True)


def spawn(name, char, tex_dir, loc=(0, 0, 0), rot_z=0.0, stud=None, face='neutral', coll=None):
    if not os.path.isfile(RIG):
        raise SystemExit('SOFTGB rig not found at %s (set SOFTGB_DIR; the pack is not redistributable, see lib/softgb.py)' % RIG)
    with D.libraries.load(RIG, link=False) as (src, dst):
        dst.collections = ['Starter Blocky Rig']
    cc = dst.collections[0]; cc.name = name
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
