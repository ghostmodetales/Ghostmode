"""Ghostmode's OWN classic-R6 block body (2027-01-01), built entirely in code, with no imported asset.

Why: the SoftGB rig may not be redistributed, so it is lost whenever the cloud container is replaced and only the
owner can restore it. This body is our own geometry, so it lives in the repo and always works. softgb.spawn() uses
it automatically when the SoftGB .blend is missing (or when RIG=block is set) and prints RIG=block.

It copies SoftGB's INTERFACE, not its mesh, so every episode, the painter, the exporter and the player run unchanged:
- collection 'Starter Blocky Rig'
- objects Torso / Head / Left Arm / Right Arm / Left Leg / Right Leg, skinned with an Armature modifier, one vertex
  group each (bake_place.rigidify() re-parents them to their bones)
- bones Root, Uppertorso, Head, Upperarm.L/R, Upperleg.L/R (same axes: rest faces +Y, X+ swings a limb forward,
  Head X+ looks up)
- one material with 'Image Texture' (body atlas on UV 'Faceless'), 'Face Texture' (decal on UV 'Face') and 'Mix.001'
Proportions are classic R6 in studs: legs 1x1x2, torso 2x1x2, arms 1x1x2, head a rounded cylinder 1.2 x 1.2, 5.1 tall.
  python -c "import blockrig; blockrig.dump_uvw('uvw.json')"   (bpy) -> the layout itt/softgb/paint.py paints into
"""
import math
import bpy, bmesh
from mathutils import Vector, Matrix

D = bpy.data
# part: (bone, x0, x1, y0, y1, z0, z1)  (studs; +X = the wearer's right, front = +Y)
BOX = {'Torso': ('Uppertorso', -1, 1, -0.5, 0.5, 2, 4),
       'Right Arm': ('Upperarm.R', 1.02, 2.02, -0.5, 0.5, 2, 4), 'Left Arm': ('Upperarm.L', -2.02, -1.02, -0.5, 0.5, 2, 4),
       'Right Leg': ('Upperleg.R', 0.01, 1.0, -0.5, 0.5, 0, 2), 'Left Leg': ('Upperleg.L', -1.0, -0.01, -0.5, 0.5, 0, 2)}
BONES = {'Root': (None, (0, 0, 0), (0, 0, 2)), 'Uppertorso': ('Root', (0, 0, 2), (0, 0, 4)),
         'Head': ('Uppertorso', (0, 0, 4.0), (0, 0, 5.0)),
         'Upperarm.R': ('Uppertorso', (1.52, 0, 3.55), (1.52, 0, 2.2)), 'Upperarm.L': ('Uppertorso', (-1.52, 0, 3.55), (-1.52, 0, 2.2)),
         'Upperleg.R': ('Root', (0.5, 0, 2.0), (0.5, 0, 0.2)), 'Upperleg.L': ('Root', (-0.5, 0, 2.0), (-0.5, 0, 0.2))}
HEAD_R, HEAD_Z0, HEAD_Z1 = 0.6, 3.92, 5.08
BEVEL = 0.06
CELLS = 6                              # UV atlas grid for the body boxes (6 parts x 6 faces)


def _box(name, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=BEVEL, segments=2, affect='EDGES', profile=0.5)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def _head(name):
    """classic R6 head: a cylinder with rounded top and bottom rims (the shape everyone recognises)"""
    bm = bmesh.new()
    N, rim = 40, 0.2
    prof = []                            # (radius, z) from the bottom centre up to the top centre
    for k in range(5):
        a = math.pi / 2 * k / 4
        prof.append((HEAD_R - rim + rim * math.sin(a), HEAD_Z0 + rim - rim * math.cos(a)))
    for k in range(5):
        a = math.pi / 2 * k / 4
        prof.append((HEAD_R - rim + rim * math.cos(a), HEAD_Z1 - rim + rim * math.sin(a)))
    rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r * math.sin(2 * math.pi * i / N), r * math.cos(2 * math.pi * i / N), z)) for i in range(N)])
    for a_, b_ in zip(rings[:-1], rings[1:]):
        for i in range(N):
            bm.faces.new((a_[i], a_[(i + 1) % N], b_[(i + 1) % N], b_[i]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def _uv(me, part, k):
    """UV 'Faceless' (body atlas): each box face gets its own cell of part row k. UV 'Face' (decal): the head front as
    a cylinder strip +-1 rad wide, full head height (paint.face() draws eyes at 43 % from the top)."""
    uvb = me.uv_layers.new(name='Faceless'); uvf = me.uv_layers.new(name='Face')
    x0, x1, y0, y1, z0, z1 = (BOX[part][1:] if part in BOX else (-HEAD_R, HEAD_R, -HEAD_R, HEAD_R, HEAD_Z0, HEAD_Z1))
    cell = 1.0 / CELLS; pad = cell * 0.04
    for p in me.polygons:
        n = p.normal; ax = max(range(3), key=lambda i: abs(n[i])); sg = n[ax] > 0
        col = ax * 2 + (0 if sg else 1)
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            X = (co.x - x0) / (x1 - x0); Y = (co.y - y0) / (y1 - y0); Z = (co.z - z0) / (z1 - z0)
            s, t = {0: (Y, Z), 1: (X, Z), 2: (X, Y)}[ax]
            uvb.data[li].uv = (col * cell + pad + s * (cell - 2 * pad), k * cell + pad + t * (cell - 2 * pad))
            if part == 'Head':
                th = math.atan2(co.x, co.y)
                u = 0.5 - th / 2.0 if abs(th) < 1.15 else -0.2
                uvf.data[li].uv = (u, (co.z - HEAD_Z0) / (HEAD_Z1 - HEAD_Z0))
            else:
                uvf.data[li].uv = (-0.2, -0.2)          # outside the decal: transparent


def _material():
    m = D.materials.new('BlockRig')
    m.use_nodes = True
    nt = m.node_tree; N = nt.nodes
    b = N['Principled BSDF']
    body = N.new('ShaderNodeTexImage'); body.name = 'Image Texture'
    face = N.new('ShaderNodeTexImage'); face.name = 'Face Texture'; face.extension = 'CLIP'
    ub = N.new('ShaderNodeUVMap'); ub.uv_map = 'Faceless'
    uf = N.new('ShaderNodeUVMap'); uf.uv_map = 'Face'
    mix = N.new('ShaderNodeMix'); mix.name = 'Mix.001'; mix.data_type = 'RGBA'
    nt.links.new(ub.outputs['UV'], body.inputs['Vector'])
    nt.links.new(uf.outputs['UV'], face.inputs['Vector'])
    nt.links.new(body.outputs['Color'], mix.inputs[6])
    nt.links.new(face.outputs['Color'], mix.inputs[7])
    nt.links.new(face.outputs['Alpha'], mix.inputs['Factor'])
    nt.links.new(mix.outputs[2], b.inputs['Base Color'])
    return m


def build():
    """a fresh 'Starter Blocky Rig' collection (not linked to a scene), like loading it from the SoftGB .blend"""
    cc = D.collections.new('Starter Blocky Rig')
    ad = D.armatures.new('BlockRig'); arm = D.objects.new('Armature', ad); cc.objects.link(arm)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    for bn, (par, h, t) in BONES.items():
        eb = ad.edit_bones.new(bn); eb.head = h; eb.tail = t; eb.roll = 0.0
        if par:
            eb.parent = ad.edit_bones[par]; eb.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.scene.collection.objects.unlink(arm)
    m = _material()
    for k, part in enumerate(list(BOX) + ['Head']):
        me = _head(part) if part == 'Head' else _box(part, *BOX[part][1:])
        _uv(me, part, k)
        me.materials.append(m)
        o = D.objects.new(part, me); cc.objects.link(o)
        if part == 'Head':              # like SoftGB: origin at the head centre, face = the object's local -Z
            me.transform(Matrix.Rotation(math.radians(-90), 4, 'X') @ Matrix.Translation((0, 0, -4.5)))
            o.location = (0, 0, 4.5); o.rotation_euler = (math.radians(90), 0, 0)
        o.parent = arm
        vg = o.vertex_groups.new(name='Head' if part == 'Head' else BOX[part][0])
        vg.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
        md = o.modifiers.new('Armature', 'ARMATURE'); md.object = arm
    return cc


def dump_uvw(path):
    """the rest-pose dump paint.py paints into (same format as itt/softgb/dump_uv.py)"""
    import json
    cc = build()
    out = {}
    for o in cc.objects:
        if o.type != 'MESH':
            continue
        me = o.data; M = o.matrix_world; Nm = M.to_3x3().inverted().transposed()
        rec = dict(hide=False, uvs={})
        for uvn in me.uv_layers.keys():
            uv = me.uv_layers[uvn].data
            rec['uvs'][uvn] = [dict(n=list((Nm @ f.normal).normalized()), uv=[list(uv[i].uv) for i in f.loop_indices],
                                    co=[list(M @ me.vertices[me.loops[i].vertex_index].co) for i in f.loop_indices]) for f in me.polygons]
        out[o.name.split('.')[0]] = rec
    json.dump(out, open(path, 'w'))
    return path
