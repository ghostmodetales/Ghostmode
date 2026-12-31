"""Fast pipeline step 1 (Blender, headless): build ONE EP02 place exactly as ep02.py does, then export what the
Three.js player needs. Nothing is rendered by Blender.

  /home/user/bpyenv/bin/python bake_place.py -- ST [--bake 1]

Writes /home/user/softgb_private/fast/<EP>/<PLACE>/ (contains SoftGB meshes + textures: NEVER commit/upload):
  scene.glb     every mesh that is ever visible (static ones keep their transform; moving ones get it per frame)
  meta.json     frames, camera/lights/objects/materials/faces lists, sky, record layout
  tracks.bin    Float32 per frame: camera, moving objects (matrix + visible), lights, animated emission, sky, faces
  tex/          baked procedural colour maps (cache: reused while the material hash is unchanged)

Coordinates: Blender Z-up -> glTF/Three Y-up, C = (x, y, z) -> (x, z, -y).
  mesh node world  = C * M * C^-1   (vertex data were converted by C on export)
  camera / light   = C * M          (both look down local -Z with +Y up in Blender and Three)
"""
import sys, os, json, time, re, math, runpy, hashlib, struct
HERE = os.path.dirname(os.path.abspath(__file__))
EPN = os.environ.get('EP', 'ep02')                 # episode folder (EP=ep03 python bake_place.py -- ST)
EP = os.path.join(HERE, '..', EPN)
a = sys.argv[sys.argv.index('--') + 1:]
PLACE = a[0].upper()
OPT = dict(zip([x.lstrip('-') for x in a[1::2]], a[2::2]))
OUT = os.path.join('/home/user/softgb_private/fast', EPN, PLACE)
os.makedirs(os.path.join(OUT, 'tex'), exist_ok=True)
T0 = time.time()
sys.argv = [os.path.join(EP, EPN + '.py'), '--', '--place', PLACE, '--engine', 'eevee', '--list', '1']
try:
    runpy.run_path(os.path.join(EP, EPN + '.py'), run_name='__main__')
except SystemExit:
    pass
import builtins, bpy
from mathutils import Matrix, Vector
E = builtins.EP02
if os.environ.get('BP_HOOK'):
    exec(open(os.environ['BP_HOOK']).read()); sys.exit(0)
sc = bpy.context.scene
MINE, END, CAST, FACE, TEX = E['MINE'], E['END'], E['CAST'], E['FACE'], E['TEX']
cam = sc.camera
print('BUILD %.1fs' % (time.time() - T0), flush=True)

C = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
CI = C.inverted()


def colmajor(m):
    return [m[r][c] for c in range(4) for r in range(4)]


def sanitize(n):                                      # = THREE.PropertyBinding.sanitizeNodeName
    return re.sub(r'[\[\]\.:\/]', '', re.sub(r'\s', '_', n))


def fcurve_paths(idb):
    ad = idb.animation_data
    out = set()
    if ad and ad.action:
        import hz
        out |= {fc.data_path for fc in hz._fcurves(ad.action)}
    if ad:
        out |= {d.data_path for d in ad.drivers}
    return out


def moves(o):
    """does the object's world transform or visibility ever change?"""
    x = o
    while x:
        p = fcurve_paths(x) - {'hide_viewport'}
        p = {q for q in p if not q.startswith('modifiers')}
        if p or x.constraints or x.type == 'ARMATURE':
            return True
        x = x.parent
    return False


# ---------------------------------------------------------------- framing QC (OPT --qc 1: check and exit, ~build time only)
def framing_qc(lead=('lily',), found=None):
    """per shot at 25/55/85 %: rays from the camera to every on-screen character's head (face centre + 4 offsets).
    BLOCKED = something else covers it (tree, pole, post, prop); SMALL = the protagonist's head is < 6 % of frame height."""
    from bpy_extras.object_utils import world_to_camera_view
    dg = bpy.context.evaluated_depsgraph_get()
    bad = 0
    for s in MINE:
        for frac in (0.25, 0.55, 0.85):
            f = int(s['f0'] + frac * (s['f1'] - s['f0']))
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
            cp = cam.matrix_world.translation
            for n, a in CAST.items():
                hp = a.head.matrix_world.translation
                if hp.z < -10:                                   # parked off-stage underground
                    continue
                v = world_to_camera_view(sc, cam, hp)
                if not (0.02 < v.x < 0.98 and 0.02 < v.y < 0.98 and v.z > 0):
                    continue
                mine = set(a.coll.all_objects) | set(a.rig.children_recursive)
                hits = 0
                for d in ((0, 0, 0), (0.06, 0, 0), (-0.06, 0, 0), (0, 0, 0.06), (0, 0, -0.06)):
                    tgt = hp + Vector(d)
                    dirv = tgt - cp
                    o_, left = cp.copy(), dirv.length - 0.12
                    while left > 0:                              # skip objects that never render (hidden helpers)
                        ok, loc, nrm, idx, ob, mx = sc.ray_cast(dg, o_, dirv.normalized(), distance=left)
                        if not ok:
                            break
                        if ob.original.hide_render or ob.original in mine or ob.name.endswith('_csh'):
                            left -= (loc - o_).length + 0.002; o_ = loc + dirv.normalized() * 0.002
                            continue
                        hits += 1; blocker = ob.name
                        break
                if hits >= 3:
                    bad += 1
                    print('QC BLOCKED %-14s f%4d %s by %s' % (s['tag'], f, n, blocker), flush=True)
                    if found is not None:
                        found.append((s, n, bpy.data.objects.get(blocker) or bpy.data.objects.get(blocker.split('.')[0])))
                # v8 (owner brief 2027-01-01): no cropped faces, no extreme close-ups, no wide-lens close-ups
                hr = 0.62 * a.rig.scale.z                     # rig scale = metres per stud; head = 1.24 studs tall
                cr = [world_to_camera_view(sc, cam, hp + Vector(d)) for d in ((0, 0, hr), (0, 0, -hr))]
                rgt = cam.matrix_world.to_3x3() @ Vector((hr, 0, 0))
                cx = [world_to_camera_view(sc, cam, hp + k * rgt).x for k in (-1, 1)]
                hh = abs(cr[0].y - cr[1].y)
                # rig rest faces +Y; once rigidify() parents the head to its bone, the face is the head's local -Z
                ax_ = Vector((0, 0, -1)) if a.head.parent_type == 'BONE' else Vector((0, 1, 0))
                facing_cam = (a.head.matrix_world.to_3x3() @ ax_).normalized().dot((cp - hp).normalized()) > 0.1
                leads = s.get('lead', lead)                   # a shot may name its own leads (OTS backs and wides are not leads)
                if facing_cam and (max(cr[0].y, cr[1].y) > 0.985 or min(cr[0].y, cr[1].y) < 0.015 or min(cx) < 0.0 or max(cx) > 1.0):
                    bad += 1; print('QC CROP    %-14s f%4d %s face cut by the frame edge' % (s['tag'], f, n), flush=True)
                elif hh > 0.42:
                    bad += 1; print('QC ECU     %-14s f%4d %s head %.0f%% of frame (max 42%%)' % (s['tag'], f, n, 100 * hh), flush=True)
                if n in leads and frac == 0.55 and hh > 0.16 and cam.data.lens < 32:
                    bad += 1; print('QC WIDE    %-14s f%4d close-up on %s at %dmm (use 35-50mm)' % (s['tag'], f, n, cam.data.lens), flush=True)
                if n in leads and frac == 0.55:
                    fwd = (a.head.matrix_world.to_3x3() @ ax_).normalized()
                    tocam = (cp - hp).normalized()
                    if fwd.dot(tocam) < -0.2:
                        bad += 1
                        print('QC BACK    %-14s f%4d %s faces away (dot %.2f)' % (s['tag'], f, n, fwd.dot(tocam)), flush=True)
                    top = world_to_camera_view(sc, cam, hp + Vector((0, 0, 0.18))).y
                    bot = world_to_camera_view(sc, cam, hp - Vector((0, 0, 0.18))).y
                    if abs(top - bot) < 0.06:
                        bad += 1
                        print('QC SMALL   %-14s f%4d %s head %.0f%% of frame' % (s['tag'], f, n, 100 * abs(top - bot)), flush=True)
        # NEAR: a character part closer than 0.6 m to the lens reads as a giant arm/torso (EP05 'oversized arms')
        for frac in (0.25, 0.55, 0.85):
            f = int(s['f0'] + frac * (s['f1'] - s['f0'])); sc.frame_set(f)
            cp = cam.matrix_world.translation; cinv = cam.matrix_world.inverted()
            for n, a in CAST.items():
                if a.head.matrix_world.translation.z < -10:
                    continue
                for ob in a.coll.all_objects:
                    if ob.type != 'MESH' or ob.hide_render or ob.name.endswith('_csh'):
                        continue
                    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
                    ctr = sum(pts, Vector()) / 8
                    if (cinv @ ctr).z > -0.05:                       # behind the camera
                        continue
                    if min((p_ - cp).length for p_ in pts + [ctr]) < 0.6:
                        bad += 1; print('QC NEAR    %-14s f%4d %s too close to the lens (foreground limb)' % (s['tag'], f, ob.name), flush=True)
                        break
    print('QC DONE %s problems %d' % (PLACE, bad), flush=True)
    return bad


def fix_first_keys():
    """a rig's first location key is held back to frame 1, so a character keyed later starts where it will be later
    (EP03 L06 bug). Key every rig at frame 1 at its spawn position, CONSTANT until its first own key."""
    n = 0
    for a in CAST.values():
        r = a.rig; ad = r.animation_data
        if not (ad and ad.action) or 'spawn_loc' not in r:
            continue
        import hz
        fcs = [fc for fc in hz._fcurves(ad.action) if fc.data_path in ('location', 'rotation_euler')]
        if not fcs or min(fc.keyframe_points[0].co.x for fc in fcs if len(fc.keyframe_points)) <= 1:
            continue
        for fc in fcs:
            val = r['spawn_loc'][fc.array_index] if fc.data_path == 'location' else (r['spawn_rz'] if fc.array_index == 2 else 0.0)
            k = fc.keyframe_points.insert(1, val); k.interpolation = 'CONSTANT'
        n += 1
    print('AUTO first-frame keys added for %d characters' % n, flush=True)


def auto_clear(lead):
    """permanent obstruction fix: a SMALL scenery object (tree, pole, post, shutter, bush, fence, prop; world size < 4.5 m)
    that blocks a character's face is hidden for exactly the shots where it blocks (a standard film cheat, keyed
    hide_render so it exports as visibility). Walls, houses and other characters are reported for a camera fix."""
    found = []
    framing_qc(lead, found)
    castobjs = set()
    for a in CAST.values():
        castobjs |= set(a.coll.all_objects)
    spans = {}
    for shot, who, ob in found:
        if ob is None or ob in castobjs:
            continue
        dims = ob.dimensions * max(ob.matrix_world.to_scale())
        if max(dims) > 4.5:
            continue
        spans.setdefault(ob, []).append((shot['f0'], shot['f1']))
    for ob, rr in spans.items():
        rr = sorted(set(rr)); merged = []
        for a0, a1 in rr:
            if merged and a0 <= merged[-1][1] + 1:
                merged[-1] = (merged[-1][0], max(merged[-1][1], a1))
            else:
                merged.append((a0, a1))
        ob.hide_render = False; ob.keyframe_insert('hide_render', frame=0)
        for a0, a1 in merged:
            ob.hide_render = True; ob.keyframe_insert('hide_render', frame=a0)
            ob.hide_render = False; ob.keyframe_insert('hide_render', frame=a1 + 1)
        print('AUTO hide %-18s for %s' % (ob.name, merged), flush=True)
    sc.frame_set(1)
    return len(spans)


def cast_qc():
    bad = 0
    import softgb as G_
    for n, a in CAST.items():
        want = G_.STUD.get(a.char)
        k = a.rig.scale[0] / want if want else 1.0
        if not 0.9 <= k <= 1.12:
            bad += 1; print('QC PROPORTION %s scale %.2fx of the %s standard' % (n, k, a.char), flush=True)
    for im in bpy.data.images:
        if im.source == 'FILE' and im.users and not im.packed_file and not os.path.exists(bpy.path.abspath(im.filepath)):
            bad += 1; print('QC MISSING texture %s (%s)' % (im.name, im.filepath), flush=True)
    return bad


def rigidify():
    """ROOT-CAUSE FIX 2026-12-31: SoftGB limbs are SKINNED (Armature modifier) and the GLB export never carried the
    skeleton, so every arm/leg/torso pose was lost and characters slid around stiff. R6 parts are rigid blocks, so each
    part is re-parented to its dominant bone (in rest pose); its world matrix then follows the pose (incl. bone scale)
    and is recorded per frame like any moving object."""
    n = 0
    for a in CAST.values():
        rig = a.rig
        rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
        for o in list(a.coll.all_objects):
            md = next((m for m in o.modifiers if m.type == 'ARMATURE'), None) if o.type == 'MESH' else None
            if not md:
                continue
            w = {}
            for v in o.data.vertices:
                for g in v.groups:
                    w[g.group] = w.get(g.group, 0.0) + g.weight
            names = [(wt, o.vertex_groups[i].name) for i, wt in w.items() if o.vertex_groups[i].name in rig.pose.bones]
            if not names:
                continue
            bone = max(names)[1]
            mw = o.matrix_world.copy()
            o.modifiers.remove(md)
            o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = bone
            bpy.context.view_layer.update()
            o.matrix_world = mw
            n += 1
        rig.data.pose_position = 'POSE'
    bpy.context.view_layer.update()
    print('RIGID %d skinned parts attached to their bones' % n, flush=True)


def alive():
    """NATURAL MOVEMENT (2026-12-31): a held pose (same bone rotation for >= 24 frames) gets subtle in-between keys:
    breathing on the upper torso, slow head drift, a little arm sway. Characters never freeze during narration.
    Deterministic (phase from the name). Off with --alive 0."""
    import hz
    AMP = {'Head': (0.035, 0.05, 0.025), 'Uppertorso': (0.022, 0.0, 0.012), 'Upperarm.L': (0.05, 0.0, 0.03), 'Upperarm.R': (0.05, 0.0, 0.03)}
    n = 0
    for a in CAST.values():
        ad = a.rig.animation_data
        if not (ad and ad.action):
            continue
        ph = (sum(map(ord, a.name)) % 17) / 17 * 6.28
        for fc in list(hz._fcurves(ad.action)):
            dp = fc.data_path
            if not dp.endswith('rotation_euler') or 'pose.bones' not in dp:
                continue
            bone = dp.split('"')[1]
            if bone not in AMP:
                continue
            amp = AMP[bone][fc.array_index]
            if not amp:
                continue
            kps = [(k.co.x, k.co.y, k.interpolation) for k in fc.keyframe_points]
            for (f0, v0, i0), (f1, v1, _) in zip(kps[:-1], kps[1:]):
                if f1 - f0 < 24 or abs(v1 - v0) > 1e-4 or i0 == 'CONSTANT':
                    continue
                f = f0 + 12
                while f < f1 - 8:
                    k = fc.keyframe_points.insert(f, v0 + amp * math.sin(ph + f * 0.21 + fc.array_index), options={'FAST'})
                    k.interpolation = 'BEZIER'; n += 1
                    f += 12
            fc.update()
    print('ALIVE %d idle keys added' % n, flush=True)


rigidify()
if OPT.get('alive', '1') == '1':
    alive()
LEAD = tuple(OPT.get('lead', 'lily').split(','))
fix_first_keys()
cast_qc()
if OPT.get('autoclear', '1') == '1':
    auto_clear(LEAD)
if OPT.get('qc') == '1':
    framing_qc(LEAD)
    sys.exit(0)


# ---------------------------------------------------------------- frames of this place
frames = []
for s in MINE:
    frames += list(range(s['f0'], s['f1'] + 1))
frames = sorted(set(f for f in frames if 1 <= f <= END))

# ---------------------------------------------------------------- which meshes exist, which move
meshes = sorted((o for o in sc.objects if o.type in ('MESH', 'FONT', 'CURVE')), key=lambda o: o.name)   # stable order: tracks.bin slots must match meta across runs
dyn, stat = [], []
for o in meshes:
    if moves(o):
        dyn.append(o)
    elif not o.hide_render:
        stat.append(o)
# a moving object that is hidden in every frame of this place is dropped below (after sampling)
print('MESHES', len(meshes), 'dynamic', len(dyn), 'static', len(stat), 'frames', len(frames), flush=True)


# ---------------------------------------------------------------- materials: classify + optional colour bake
def bsdf(m):
    return next((n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None) if m and m.node_tree else None


def mat_info(m):
    d = dict(name=m.name, kind='flat', color=[0.6, 0.6, 0.6], emit=[0, 0, 0], emit_str=0.0, alpha=1.0, rough=0.5,
             metal=0.0, transmission=0.0)
    nt = m.node_tree
    if nt is None:
        d['color'] = list(m.diffuse_color[:3]); return d
    em = next((n for n in nt.nodes if n.bl_idname == 'ShaderNodeEmission'), None)
    b = bsdf(m)
    if b is None and em is not None:
        d.update(kind='emit', emit=list(em.inputs['Color'].default_value[:3]), emit_str=em.inputs['Strength'].default_value,
                 color=list(em.inputs['Color'].default_value[:3]))
        return d
    if b is None:
        return d
    bc = b.inputs['Base Color']
    d['color'] = list(bc.default_value[:3])
    d['rough'] = b.inputs['Roughness'].default_value
    d['metal'] = b.inputs['Metallic'].default_value
    d['alpha'] = b.inputs['Alpha'].default_value
    d['transmission'] = b.inputs['Transmission Weight'].default_value if 'Transmission Weight' in b.inputs else 0.0
    d['emit'] = list(b.inputs['Emission Color'].default_value[:3]) if 'Emission Color' in b.inputs else [0, 0, 0]
    d['emit_str'] = b.inputs['Emission Strength'].default_value if 'Emission Strength' in b.inputs else 0.0
    if bc.links:
        imgs = [n for n in nt.nodes if n.bl_idname == 'ShaderNodeTexImage' and n.image]
        d['kind'] = 'image' if (len(imgs) == 1 and bc.links[0].from_node == imgs[0]) else 'procedural'
        if d['kind'] == 'image':
            d['image'] = bpy.path.abspath(imgs[0].image.filepath)
    if 'Face Texture' in nt.nodes:
        d['kind'] = 'character'
    return d


CHARMAT = {a.mat.name: a for a in CAST.values()}
# ---------------------------------------------------------------- clean game materials (2026-12-31)
# static surfaces whose procedural material matches a category get a generated tiling texture + world-scale UVs instead
# of a baked noise map (no blotches, no stretching, same palette: tint = the surface's previous average colour).
if OPT.get('rbxmat', '1') == '1':
    import rbxmat
    t_ = time.time(); nrep = 0; rtex = os.path.join(OUT, 'rbxtex'); made = {}
    def _avg(o):
        pth = os.path.join(OUT, 'tex', sanitize(o.name) + '.jpg')
        if not os.path.exists(pth):
            return None
        im = bpy.data.images.load(pth, check_existing=True)
        import numpy as _np
        a = _np.empty(len(im.pixels), _np.float32); im.pixels.foreach_get(a)
        a = a.reshape(-1, 4)[:, :3].mean(0)
        return tuple(float(x) for x in a)
    def _basecol(m):
        if not (m and m.use_nodes):
            return None
        for nd in m.node_tree.nodes:
            if nd.type == 'BSDF_PRINCIPLED' and not nd.inputs['Base Color'].is_linked:
                c = nd.inputs['Base Color'].default_value
                return tuple(float(max(0.0, x)) ** (1 / 2.2) for x in c[:3])      # linear -> sRGB
        return None
    for o in stat:
        if o.type != 'MESH' or not o.data.materials or o.children or o.animation_data:
            continue
        cats = [rbxmat.category(m.name) if m else None for m in o.data.materials]
        if not all(cats):
            continue
        col = _avg(o)
        if col is None:                                   # v8: new props (trees, street dressing) have no cached bake yet
            col = _basecol(o.data.materials[0])
        if col is None:
            continue
        if o.data.users > 1:
            o.data = o.data.copy()
        if max(abs(x - 1) for x in o.scale) > 1e-3:
            o.data.transform(Matrix.Diagonal(tuple(o.scale) + (1,))); o.scale = (1, 1, 1)
        rbxmat.box_uv(o, cats[0][1])
        for i, (m, (cat, tile)) in enumerate(zip(list(o.data.materials), cats)):
            k = (m.name, cat)
            if k not in made:
                made[k] = rbxmat.material(m.name, cat, rbxmat.texture(cat, col, rtex))
            o.data.materials[i] = made[k]
        nrep += 1
    print('RBXMAT %d surfaces -> clean game materials (%d) %.1fs' % (nrep, len(made), time.time() - t_), flush=True)

used = {}
for o in meshes:
    for s in getattr(o.data, 'materials', []):
        if s:
            used[s.name] = s

BAKE = OPT.get('bake', '1') == '1'
baked = {}


MATS = {n: mat_info(m) for n, m in used.items()}
PROC = {n for n, d in MATS.items() if d['kind'] == 'procedural'}
OBJBAKE = {}
if BAKE:
    t = time.time()
    cache_p = os.path.join(OUT, 'tex', 'cache.json')
    cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
    todo, restore = [], []
    keep = set(dyn) | set(stat)
    for o in meshes:
        if o not in keep or o.type != 'MESH' or not any(s and s.name in PROC for s in o.data.materials):
            continue
        if o.data.users > 1:
            o.data = o.data.copy()
        # fix 2026-12-31: procedural wood/brick/plaster use OBJECT coordinates, so on a scaled box the pattern stretches
        # with the scale (huge porch grain). Apply the scale into the mesh so 1 unit = 1 m on every static object.
        if o in stat and not o.children and max(abs(x - 1) for x in o.scale) > 1e-3 and not o.animation_data:
            o.data.transform(Matrix.Diagonal(tuple(o.scale) + (1,))); o.scale = (1, 1, 1)
        key = hashlib.md5(('v2|%s|%s|%d' % (o.name, ','.join(s.name for s in o.data.materials if s), len(o.data.vertices))).encode()).hexdigest()
        area = sum(p.area for p in o.data.polygons) * max(o.matrix_world.to_scale()) ** 2
        # texel density, not area classes: ~300 px per metre (smart-project packs ~60 %), 128..2048
        size = 128
        while size < 2048 and size < (area ** 0.5) * 300:
            size *= 2
        path = os.path.join(OUT, 'tex', sanitize(o.name) + '.jpg')
        hit = cache.get(o.name, {}).get('key') == key and os.path.exists(path)
        # deterministic unwrap (same result every build, so a cached image still fits)
        me = o.data
        if 'bake' not in me.uv_layers:
            me.uv_layers.new(name='bake')
        me.uv_layers.active = me.uv_layers['bake']
        o.hide_viewport = False
        with bpy.context.temp_override(active_object=o, selected_editable_objects=[o], object=o, edit_object=o):
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.006)
            bpy.ops.object.mode_set(mode='OBJECT')
        uvi = list(me.uv_layers.keys()).index('bake')
        OBJBAKE[o.name] = dict(path=path, uv=uvi)
        cache[o.name] = dict(key=key)
        if hit:
            continue
        img = bpy.data.images.new('bk_' + o.name, size, size)
        img.filepath_raw = path; img.file_format = 'JPEG'
        for i, s in enumerate(me.materials):
            if s and s.name in PROC:
                mc = s.copy(); me.materials[i] = mc; restore.append((me, i, s))
                tn = mc.node_tree.nodes.new('ShaderNodeTexImage'); tn.image = img; mc.node_tree.nodes.active = tn
        todo.append((o, img))
    if todo:
        # bake in a scene that holds ONLY these objects (Cycles re-syncs the scene per baked object)
        bsc = bpy.data.scenes.new('BAKE'); bsc.world = None
        bsc.render.engine = 'CYCLES'; bsc.cycles.samples = 1; bsc.cycles.use_denoising = False; bsc.cycles.device = 'CPU'
        bsc.render.bake.use_pass_direct = False; bsc.render.bake.use_pass_indirect = False; bsc.render.bake.margin = 3
        objs = [o for o, _ in todo]
        for o in objs:
            bsc.collection.objects.link(o)
        vl = bsc.view_layers[0]
        bpy.context.window_manager.windows and None
        for o in objs:
            o.hide_render = False
        tb = time.time()
        for o, img in todo:
            for x in objs:
                x.select_set(x is o, view_layer=vl)
            vl.objects.active = o
            with bpy.context.temp_override(scene=bsc, view_layer=vl, active_object=o, selected_editable_objects=[o], selected_objects=[o], object=o):
                bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, uv_layer='bake')
        print('BAKECALL %.1fs' % (time.time() - tb), flush=True)
        for o, img in todo:
            img.save()
        for me, i, s in restore:
            me.materials[i] = s
        for o in objs:
            bsc.collection.objects.unlink(o)
        bpy.data.scenes.remove(bsc)
    json.dump(cache, open(cache_p, 'w'))
    print('BAKE %d objects (%d new) %.1fs' % (len(OBJBAKE), len(todo), time.time() - t), flush=True)

# ---------------------------------------------------------------- export the GLB (UV layer 'bake' becomes TEXCOORD_n)
for x in bpy.context.view_layer.objects:
    x.select_set(False)
exp = []
for o in dyn + stat:
    try:
        o.hide_viewport = False; o.hide_set(False); o.select_set(True); exp.append(o)
    except RuntimeError:
        pass
sc.frame_set(frames[0])
# triangle budget for the software rasteriser: hair subdivision 2 -> 1 (25k -> 6k tris per head of hair)
HAIR_LEVEL = int(OPT.get('hair', '2'))          # 2026-12-31: smooth hair silhouette (was 1)
for o in exp:
    for md in o.modifiers:
        if md.type == 'SUBSURF' and o.name.endswith('_hair'):
            ad = o.animation_data
            for dp in ('levels', 'render_levels'):
                if ad:
                    try: o.driver_remove('modifiers["%s"].%s' % (md.name, dp))
                    except TypeError: pass
            md.levels = min(md.levels, HAIR_LEVEL); md.render_levels = min(md.render_levels, HAIR_LEVEL)
t = time.time()
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'scene.glb'), export_format='GLB', use_selection=True,
                          export_apply=True, export_animations=False, export_lights=False, export_cameras=False,
                          export_yup=True, export_image_format='JPEG', export_jpeg_quality=92,
                          export_texcoords=True, export_normals=True, export_materials='EXPORT')
print('EXPORT %.1fs %d objects %d KB' % (time.time() - t, len(exp), os.path.getsize(os.path.join(OUT, 'scene.glb')) // 1024), flush=True)

# ---------------------------------------------------------------- per-frame tracks
lights = [o for o in sc.objects if o.type == 'LIGHT']
anim_mats = []
for n, m in used.items():
    if m.node_tree and m.node_tree.animation_data and m.node_tree.animation_data.action:
        anim_mats.append(m)
w = sc.world
wn = w.node_tree.nodes if w and w.node_tree else {}
ramp = next((n for n in wn if n.bl_idname == 'ShaderNodeValToRGB'), None) if wn else None
bgn = wn.get('Background') if wn else None
chars = [a for a in CAST.values()]
EXPRS = {a.name: sorted({e for _, e in FACE[a.name]}) or ['neutral'] for a in chars}


def expr_at(a, f):
    ks = sorted(FACE[a.name])
    e = ks[0][1] if ks else 'neutral'
    for kf, ke in ks:
        if kf <= f:
            e = ke
    return EXPRS[a.name].index(e) if e in EXPRS[a.name] else 0


def emit_strength(m):
    nt = m.node_tree
    em = next((n for n in nt.nodes if n.bl_idname == 'ShaderNodeEmission'), None)
    if em:
        return em.inputs['Strength'].default_value
    b = bsdf(m)
    return b.inputs['Emission Strength'].default_value if b and 'Emission Strength' in b.inputs else 0.0


def sky():
    if ramp is None:
        return [0.5, 0.5, 0.6, 0.5, 0.5, 0.6, 1.0]
    e0, e1 = ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color
    return list(e0[:3]) + list(e1[:3]) + [bgn.inputs['Strength'].default_value if bgn else 1.0]


REC = 16 + 1 + len(dyn) * 17 + len(lights) * 11 + len(anim_mats) + 7 + len(chars)
t = time.time()
vis_any = [False] * len(dyn)
TRK = os.path.join(OUT, 'tracks.bin')
reuse = OPT.get('tracks', '1') == '0' and os.path.exists(TRK) and os.path.exists(os.path.join(OUT, 'meta.json'))
if reuse:
    vis_any = [d['ever_visible'] for d in json.load(open(os.path.join(OUT, 'meta.json')))['dynamic']]
with open(TRK + ('.unused' if reuse else ''), 'wb') as fh:
    for f in ([] if reuse else frames):
        sc.frame_set(f)
        r = colmajor(C @ cam.matrix_world)
        sw = cam.data.sensor_width
        r.append(2 * math.atan(sw / (2 * cam.data.lens)))           # vertical fov (portrait, sensor fit AUTO)
        for i, o in enumerate(dyn):
            v = 0.0 if o.hide_render else 1.0
            if v:
                vis_any[i] = True
            r += colmajor(C @ o.matrix_world @ CI) + [v]
        for L in lights:
            mw = L.matrix_world
            p = C @ mw.translation
            d = C @ (mw.to_3x3() @ Vector((0, 0, -1)))
            r += [p.x, p.y, p.z, d.x, d.y, d.z, L.data.energy, *L.data.color, 0.0 if L.hide_render else 1.0]
        r += [emit_strength(m) for m in anim_mats]
        r += sky()
        r += [float(expr_at(a, f)) for a in chars]
        assert len(r) == REC, (len(r), REC)
        fh.write(struct.pack('<%df' % REC, *r))
print('TRACKS %.1fs %d frames x %d floats' % (time.time() - t, len(frames), REC), flush=True)

meta = dict(place=PLACE, frames=frames, rec=REC, res=[sc.render.resolution_x, sc.render.resolution_y],
            exposure=sc.view_settings.exposure, look=sc.view_settings.look,
            dynamic=[dict(name=sanitize(o.name), bname=o.name, ever_visible=vis_any[i],
                          shadow_only=(not o.visible_camera), cast=o.visible_shadow) for i, o in enumerate(dyn)],
            static=[dict(name=sanitize(o.name), shadow_only=(not o.visible_camera), cast=o.visible_shadow) for o in stat],
            lights=[dict(name=L.name, type=L.data.type, size=getattr(L.data, 'size', 0.1),
                         spot=getattr(L.data, 'spot_size', 0.0), blend=getattr(L.data, 'spot_blend', 0.0),
                         shadow=L.data.use_shadow) for L in lights],
            anim_mats=[m.name for m in anim_mats],
            mats=MATS, objbake={sanitize(k): v for k, v in OBJBAKE.items()}, proc=sorted(PROC),
            chars=[dict(name=a.name, char=a.char, mat=a.mat.name,
                        body=bpy.path.abspath(a.mat.node_tree.nodes['Image Texture'].image.filepath),
                        faces=[os.path.join(TEX, '%s_face_%s.png' % (a.char, e)) for e in EXPRS[a.name]]) for a in chars])
json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w'))
print('DONE %s %.1fs' % (PLACE, time.time() - T0), flush=True)
