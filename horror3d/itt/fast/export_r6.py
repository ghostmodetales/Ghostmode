"""Export our R6 cast (lib/blockrig.py body + lib/gamehair.py layered hair + itt/softgb/paint.py clothing and face
decals) as mesh data for the Remotion/three.js reels engine (reels/*/src/hat/r6.ts). Owner brief 2027-01-01:
"replace the template's visual assets with the best character assets from our previous R6 production system".

  /home/user/bpyenv/bin/python itt/fast/export_r6.py -- <out_dir> kid mom dad guest ...

Everything exported here is OUR code output (no SoftGB files): RIG=block is forced.
Per character: <out>/<char>.json (parts, materials, offsets) + <char>.bin (float32 position/normal/uv, uv1).
Coordinates: rest pose, 1 unit = 1 stud, three.js axes (y up, the face looks at +z), each part's vertices
relative to the template Char pivot it hangs on (hips / head / armL / armR / legL / legR).
"""
import os, sys, json, math, struct
os.environ['RIG'] = 'block'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT, CHARS = argv[0], argv[1:]
os.makedirs(OUT, exist_ok=True)
os.environ['GH_TEXDIR'] = OUT
import bpy
import softgb

TEX = os.environ.get('R6_TEX', '/home/user/softgb_private/tex')
HAIR_LEVEL = int(os.environ.get('R6_HAIR', '2'))
# template Char pivots (three.js, studs) - chars.ts
PIV = {'hips': (0, 0, 0), 'head': (0, 4, 0), 'armL': (-1.5, 3.9, 0), 'armR': (1.5, 3.9, 0), 'legL': (-0.5, 2, 0), 'legR': (0.5, 2, 0)}
# blender +X is the wearer's right; three x = -blender x, so the wearer's right lands on three -x (template armL)
PART = {'Torso': 'hips', 'Head': 'head', 'Right Arm': 'armL', 'Left Arm': 'armR', 'Right Leg': 'legL', 'Left Leg': 'legR'}

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)

for ch in CHARS:
    a = softgb.spawn(ch, ch, TEX, stud=1.0, face='neutral')
    a.rig.data.pose_position = 'REST'
    for o in a.coll.all_objects:
        for md in o.modifiers:
            if md.type == 'SUBSURF':
                md.levels = min(md.levels, HAIR_LEVEL) if o.name.endswith(('_hair', '_bun', '_tie', '_clip')) else md.levels
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    blob = bytearray(); parts = []; mats = {}
    for o in sorted(a.coll.all_objects, key=lambda x: x.name):
        if o.type != 'MESH' or o.hide_render:
            continue
        base = o.name[len(ch) + 1:].split('.')[0]
        grp = PART.get(base, 'head')                  # hair pieces ride on the head
        oe = o.evaluated_get(dg); me = oe.to_mesh()
        me.calc_loop_triangles()
        mw = o.matrix_world; nm = mw.to_3x3().inverted().transposed()
        px, py, pz = PIV[grp]
        uvn = [u.name for u in me.uv_layers]
        uv0 = me.uv_layers['Faceless'] if 'Faceless' in uvn else (me.uv_layers['strand'] if 'strand' in uvn else None)
        uv1 = me.uv_layers['Face'] if base == 'Head' and 'Face' in uvn else None
        by_mat = {}
        for t in me.loop_triangles:
            by_mat.setdefault(t.material_index, []).append(t)
        for mi, tris in by_mat.items():
            m = me.materials[mi] if mi < len(me.materials) else None
            mname = m.name if m else 'none'
            if mname not in mats:
                nt = m.node_tree if m else None
                img = None
                if nt:
                    if 'Face Texture' in nt.nodes and nt.nodes['Image Texture'].image:
                        img = nt.nodes['Image Texture'].image.filepath
                        kind = 'body'
                    else:
                        tn = next((n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image), None)
                        img = tn.image.filepath_raw if tn else None
                        kind = 'hair'
                    b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                    col = list(b.inputs['Base Color'].default_value)[:3] if b else [0.5, 0.5, 0.5]
                else:
                    kind, col = 'flat', [0.5, 0.5, 0.5]
                mats[mname] = dict(kind=kind, color=col, tex=os.path.basename(img) if img else None)
            off = len(blob); n = 0
            for t in tris:
                for li, vi in zip(t.loops, t.vertices):
                    co = mw @ me.vertices[vi].co
                    no = (nm @ (me.loops[li].normal if t.use_smooth else t.normal)).normalized()
                    u = uv0.data[li].uv if uv0 else (0, 0)
                    f = uv1.data[li].uv if uv1 else (-0.2, -0.2)
                    blob += struct.pack('<10f', -co.x - px, co.z - py, co.y - pz, -no.x, no.z, no.y, u[0], 1 - u[1], f[0], 1 - f[1])
                    n += 1
            # winding: the axis map (x,y,z)->(-x,z,y) is a proper rotation, so triangle order is kept
            parts.append(dict(part=grp, name=base, mat=mname, off=off, count=n, face=uv1 is not None))
        oe.to_mesh_clear()
    faces = sorted(f[len(ch) + 6:-4] for f in os.listdir(TEX) if f.startswith(ch + '_face_'))
    js = dict(char=ch, stride=10, parts=parts, mats=mats, body=ch + '_body.png', faces=faces, height=5.1)
    open(os.path.join(OUT, ch + '.bin'), 'wb').write(blob)
    json.dump(js, open(os.path.join(OUT, ch + '.json'), 'w'))
    print('R6 %s: %d parts, %d verts, %d KB' % (ch, len(parts), len(blob) // 40, len(blob) // 1024), flush=True)
    for o in list(a.coll.all_objects):
        bpy.data.objects.remove(o)
