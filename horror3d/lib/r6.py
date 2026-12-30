"""Ghostmode R6-style avatar kit (ORIGINAL models built in code; no ripped game assets, no brand marks).
Real skeletal rig: one Armature per character, every body part is a mesh parented to a bone (rigid skinning,
exactly how classic block avatars deform). Box UV clothing atlases + a drawn expression atlas on a rounded head.
  av = Avatar('kid', 'kid', loc, rot_z, variant='R6'|'R6C'|'R15')
  av.pose(t, arm_l=(fwd, side, twist), head=(nod, turn, tilt), ...)   degrees, intuitive (see _J)
  av.face(t, 'scared'); av.blink(t); av.talk(t0, t1); av.walk(t0, t1, p0, p1); av.place(t, loc, rot_z)
Textures come from horror3d/itt/r6/r6_tex.py (assets/r6/)."""
import bpy, bmesh, json, math, os
from mathutils import Vector, Matrix, Euler
import hz
D = bpy.data
R = math.radians
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'itt', 'assets', 'r6')
STUD = 0.3                     # metres per stud: R6 avatar = 5.2 studs = 1.56 m
EXPR = ['neutral', 'smile', 'happy', 'worried', 'scared', 'shock', 'sad', 'angry',
        'suspicious', 'blink', 'talk_a', 'talk_o', 'look_l', 'look_r', 'terrified', 'relief',
        'panic', 'confused', 'horrified', 'scream', 'cry', 'dread', 'gasp', 'uneasy', 'blank']   # = layout.json _face.expr
_LAYOUT = None

def layout():
    global _LAYOUT
    if _LAYOUT is None:
        _LAYOUT = json.load(open(os.path.join(ASSETS, 'layout.json')))
    return _LAYOUT

# ------------------------------------------------------------------ materials
def cloth_mat(name, img, rough=0.78, bump=0.18, sheen=0.25):
    """v3 fabric: painted map + relief from the map's own luminance (weave, seams, stitches catch the light)
    + fine fibre noise + crevice ambient occlusion (SNX-style baked-template shading)."""
    m = D.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = sheen
    b.inputs['Sheen Roughness'].default_value = 0.4
    tx = n.new('ShaderNodeTexImage'); tx.image = D.images.load(img, check_existing=True); tx.interpolation = 'Cubic'
    ao = n.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.08; ao.samples = 8
    l.new(tx.outputs['Color'], ao.inputs['Color'])
    mr = n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.62; mr.inputs['To Max'].default_value = 1.0
    l.new(ao.outputs['AO'], mr.inputs['Value'])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    l.new(tx.outputs['Color'], mx.inputs['A']); l.new(mr.outputs['Result'], mx.inputs['B'])
    l.new(mx.outputs['Result'], b.inputs['Base Color'])
    if bump:
        bw = n.new('ShaderNodeRGBToBW'); l.new(tx.outputs['Color'], bw.inputs['Color'])
        nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900.0; nz.inputs['Detail'].default_value = 4.0
        ad = n.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'
        l.new(nz.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = 0.25; l.new(bw.outputs['Val'], ad.inputs[2])
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump * 1.6; bp.inputs['Distance'].default_value = 0.002
        l.new(ad.outputs[0], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def _lin(c):
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c[:3])

_ACC = None
def accent(tex):
    global _ACC
    if _ACC is None:
        p_ = os.path.join(ASSETS, 'accent.json')
        _ACC = json.load(open(p_)) if os.path.exists(p_) else {}
    return {k: _lin(v) for k, v in _ACC.get(tex, {}).items()}

def tube(name, pts, rad, m, nseg=10, taper=None, flat=1.0, caps=True, sub=1):
    """v3: round tube along a polyline (cords, hood rims, straps). taper(u)->radius factor; flat squashes the section"""
    bm = bmesh.new()
    P = [Vector(p) for p in pts]; N = len(P)
    rings = []
    for k, p_ in enumerate(P):
        T_ = (P[min(k + 1, N - 1)] - P[max(k - 1, 0)]).normalized()
        up = Vector((0, 0, 1)) if abs(T_.z) < 0.9 else Vector((1, 0, 0))
        A_ = T_.cross(up).normalized(); B_ = A_.cross(T_).normalized()
        rr = rad * (taper(k / (N - 1)) if taper else 1.0)
        rings.append([bm.verts.new(p_ + A_ * math.cos(2 * math.pi * j / nseg) * rr + B_ * math.sin(2 * math.pi * j / nseg) * rr * flat) for j in range(nseg)])
    for k in range(N - 1):
        for j in range(nseg):
            bm.faces.new((rings[k][j], rings[k][(j + 1) % nseg], rings[k + 1][(j + 1) % nseg], rings[k + 1][j]))
    if caps:
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = hz._obj(name, bm, smooth=True); o.data.materials.append(m)
    if sub:
        sd = o.modifiers.new('sub', 'SUBSURF'); sd.levels = sub; sd.render_levels = sub
    return o

def head_mat(name, skin, atlas):
    m = D.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.42
    b.inputs['Coat Weight'].default_value = 0.15
    b.inputs['Subsurface Weight'].default_value = 0.08
    b.inputs['Subsurface Radius'].default_value = (0.6, 0.25, 0.15)
    tc = n.new('ShaderNodeTexCoord')
    sp = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['UV'], sp.inputs[0])
    mask = None
    for comp in ('X', 'Y'):
        for op, v in (('GREATER_THAN', 0.0), ('LESS_THAN', 1.0)):
            mt = n.new('ShaderNodeMath'); mt.operation = op; mt.inputs[1].default_value = v
            l.new(sp.outputs[comp], mt.inputs[0])
            if mask is None:
                mask = mt
            else:
                mm = n.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'
                l.new(mask.outputs[0], mm.inputs[0]); l.new(mt.outputs[0], mm.inputs[1]); mask = mm
    mp = n.new('ShaderNodeMapping'); mp.name = 'cell'
    G = layout().get('_face', {}).get('grid', 4)
    mp.inputs['Scale'].default_value = (1.0 / G, 1.0 / G, 1)
    im = n.new('ShaderNodeTexImage'); im.image = D.images.load(atlas, check_existing=True)
    im.extension = 'CLIP'; im.interpolation = 'Cubic'
    l.new(tc.outputs['UV'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], im.inputs['Vector'])
    al = n.new('ShaderNodeMath'); al.operation = 'MULTIPLY'
    l.new(im.outputs['Alpha'], al.inputs[0]); l.new(mask.outputs[0], al.inputs[1])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs['A'].default_value = tuple(skin) + (1,)
    l.new(al.outputs[0], mx.inputs['Factor']); l.new(im.outputs['Color'], mx.inputs['B'])
    l.new(mx.outputs['Result'], b.inputs['Base Color'])
    # face ink is a decal: a touch less glossy where the ink is
    rr = n.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.42; rr.inputs['To Max'].default_value = 0.6
    l.new(al.outputs[0], rr.inputs['Value']); l.new(rr.outputs['Result'], b.inputs['Roughness'])
    return m

def hair_mat(name, col, streak=True, shine=0.35):
    """v3 hair: strand grooves along each lock (hv), darker roots -> lighter tips (hu), per-clump tone (hid),
    a soft shine band, coat + sheen. Objects without the attributes (base cap) fall back to strand noise."""
    m = D.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.38
    b.inputs['Coat Weight'].default_value = 0.3
    b.inputs['Coat Roughness'].default_value = 0.22
    b.inputs['Sheen Weight'].default_value = 0.35
    b.inputs['Sheen Tint'].default_value = tuple(min(1, c * 1.6 + 0.15) for c in col) + (1,)
    def A(nm):
        a_ = n.new('ShaderNodeAttribute'); a_.attribute_name = nm; a_.attribute_type = 'GEOMETRY'; return a_.outputs['Fac']
    def M(op, x, y=None, v=None):
        k_ = n.new('ShaderNodeMath'); k_.operation = op
        if isinstance(x, (int, float)): k_.inputs[0].default_value = x
        else: l.new(x, k_.inputs[0])
        if y is not None:
            if isinstance(y, (int, float)): k_.inputs[1].default_value = y
            else: l.new(y, k_.inputs[1])
        return k_.outputs[0]
    hu, hv, hid = A('hu'), A('hv'), A('hid')
    # fallback strands for the cap (object space, running downwards)
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (34.0, 34.0, 2.5)
    l.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 6.0
    l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    # grooves around each lock: |sin(2pi*hv*7)| sharpened + fine noise along the lock
    g = M('ABSOLUTE', M('SINE', M('MULTIPLY', hv, 2 * math.pi * 3)))
    g = M('POWER', g, 0.35)            # 3 soft grooves: clumps, not straw
    cn = n.new('ShaderNodeCombineXYZ'); l.new(M('MULTIPLY', hv, 40.0), cn.inputs[0]); l.new(M('MULTIPLY', hu, 3.0), cn.inputs[1]); l.new(hid, cn.inputs[2])
    nz2 = n.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 2.0; nz2.inputs['Detail'].default_value = 3.0
    l.new(cn.outputs[0], nz2.inputs['Vector'])
    has = M('GREATER_THAN', M('ADD', hu, M('ADD', hv, hid)), 0.0001)       # 1 on locks, 0 on the cap
    hgt = M('ADD', M('MULTIPLY', M('ADD', M('MULTIPLY', g, 0.7), M('MULTIPLY', nz2.outputs['Fac'], 0.3)), has),
            M('MULTIPLY', nz.outputs['Fac'], M('SUBTRACT', 1.0, has)))
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.16; bp.inputs['Distance'].default_value = 0.003
    l.new(hgt, bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    # colour: root dark -> mid -> light tip, x per-clump tone, x groove shade, + shine band
    cr = n.new('ShaderNodeValToRGB')
    e0, e1 = cr.color_ramp.elements[0], cr.color_ramp.elements[1]
    e0.position, e1.position = 0.0, 1.0
    e0.color = tuple(c * 0.6 for c in col) + (1,)
    e1.color = tuple(min(1, c * 1.3 + 0.02) for c in col) + (1,)
    em = cr.color_ramp.elements.new(0.45); em.color = tuple(col) + (1,)
    tone = M('ADD', M('MULTIPLY', hu, 0.85), M('MULTIPLY', M('SUBTRACT', hid, 0.5), 0.35))
    tone = M('ADD', M('MULTIPLY', tone, has), M('MULTIPLY', nz.outputs['Fac'], M('SUBTRACT', 1.0, has)))
    l.new(tone, cr.inputs['Fac'])
    shade_ = M('ADD', 0.72, M('MULTIPLY', g, 0.28))
    sh_rgb = n.new('ShaderNodeCombineColor')
    for i in range(3): l.new(shade_, sh_rgb.inputs[i])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    l.new(cr.outputs['Color'], mx.inputs['A']); l.new(sh_rgb.outputs['Color'], mx.inputs['B'])
    # shine band near the crown (hu ~ 0.25), only on locks
    band = M('MULTIPLY', M('MAXIMUM', M('SUBTRACT', 1.0, M('MULTIPLY', M('ABSOLUTE', M('SUBTRACT', hu, 0.26)), 7.0)), 0.0), has)
    mx2 = n.new('ShaderNodeMix'); mx2.data_type = 'RGBA'; mx2.blend_type = 'SCREEN'
    l.new(M('MULTIPLY', band, shine), mx2.inputs['Factor'])
    l.new(mx.outputs['Result'], mx2.inputs['A']); mx2.inputs['B'].default_value = tuple(min(1, c * 2.2 + 0.25) for c in col) + (1,)
    # crevice occlusion so layers separate
    ao = n.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.04; ao.samples = 8
    l.new(mx2.outputs['Result'], ao.inputs['Color'])
    aof = M('ADD', M('MULTIPLY', ao.outputs['AO'], 0.45), 0.55)
    ao_rgb = n.new('ShaderNodeCombineColor')
    for i in range(3): l.new(aof, ao_rgb.inputs[i])
    mx3 = n.new('ShaderNodeMix'); mx3.data_type = 'RGBA'; mx3.blend_type = 'MULTIPLY'; mx3.inputs['Factor'].default_value = 1.0
    l.new(mx2.outputs['Result'], mx3.inputs['A']); l.new(ao_rgb.outputs['Color'], mx3.inputs['B'])
    l.new(mx3.outputs['Result'], b.inputs['Base Color'])
    return m

# ------------------------------------------------------------------ geometry
def box_part(name, part, x0, x1, y0, y1, z0, z1, m, bevel, zr=None, xr=None):
    """rounded box with box-projected UVs into the part's clothing atlas region layout.
    zr/xr = (min, max) of the FULL limb, so split R15 segments keep one continuous texture."""
    L = layout()[part]; RG = L['regions']; W, H = L['size']
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = x0 if v.co.x < 0 else x1; v.co.y = y0 if v.co.y < 0 else y1; v.co.z = z0 if v.co.z < 0 else z1
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=bevel, segments=3, profile=0.5,
                        affect='EDGES', clamp_overlap=True)
    za, zb = zr or (z0, z1); xa, xb = xr or (x0, x1)
    w, d, h = xb - xa, y1 - y0, zb - za
    for f in bm.faces:
        nx, ny, nz = f.normal
        ax = max((abs(nx), 'x'), (abs(ny), 'y'), (abs(nz), 'z'))[1]
        if ax == 'y':
            reg = 'front' if ny < 0 else 'back'
        elif ax == 'x':
            reg = 'left' if nx > 0 else 'right'
        else:
            reg = 'top' if nz > 0 else 'bottom'
        rx, ry, rw, rh = RG[reg]
        for lp in f.loops:
            x, y, z = lp.vert.co
            if reg == 'front': u, vv = (x - xa) / w, (z - za) / h
            elif reg == 'back': u, vv = (xb - x) / w, (z - za) / h
            elif reg == 'left': u, vv = (y - y0) / d, (z - za) / h
            elif reg == 'right': u, vv = (y1 - y) / d, (z - za) / h
            elif reg == 'top': u, vv = (x - xa) / w, (y - y0) / d
            else: u, vv = (x - xa) / w, (y1 - y) / d
            u = min(0.995, max(0.005, u)); vv = min(0.995, max(0.005, vv))
            lp[uvl].uv = ((rx + u * rw) / W, 1 - (ry + (1 - vv) * rh) / H)
    o = hz._obj(name, bm, smooth=False)
    me = o.data
    for p in me.polygons:
        p.use_smooth = True
    o.data.materials.append(m)
    o.modifiers.new('wn', 'WEIGHTED_NORMAL').keep_sharp = True
    return o

def head_mesh(name, rad, hgt, corner, m, seg=56, face_half=R(64)):
    """R6-style head: a cylinder with rounded caps (revolved profile); cylindrical face UVs"""
    prof = [(0.0, 0.0)]
    for k in range(7):
        a = -math.pi / 2 + k / 6 * math.pi / 2
        prof.append((rad - corner + corner * math.cos(a), corner + corner * math.sin(a)))
    for k in range(1, 7):
        a = k / 6 * math.pi / 2
        prof.append((rad - corner + corner * math.cos(a), hgt - corner + corner * math.sin(a)))
    prof.append((0.0, hgt))
    # add a few mid rings on the straight side so the face UVs interpolate well
    side = [(rad, corner + (hgt - 2 * corner) * k / 6) for k in range(1, 6)]
    prof = prof[:8] + side + prof[8:]
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    rings = []
    for (r, z) in prof:
        ring = []
        for s in range(seg):
            th = 2 * math.pi * s / seg
            ring.append(bm.verts.new((r * math.sin(th), -r * math.cos(th), z)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for s in range(seg):
            a, b = rings[i][s], rings[i][(s + 1) % seg]
            c, d = rings[i + 1][(s + 1) % seg], rings[i + 1][s]
            try:
                bm.faces.new((a, b, c, d))
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        th_c = math.atan2(f.calc_center_median().x, -f.calc_center_median().y)
        for lp in f.loops:
            x, y, z = lp.vert.co
            th = math.atan2(x, -y) if (abs(x) + abs(y)) > 1e-6 else th_c
            if abs(th_c) > R(150):
                u = -4.0
            else:
                u = th / (2 * face_half) + 0.5
            lp[uvl].uv = (u, z / hgt)
    o = hz._obj(name, bm, smooth=True)
    o.data.materials.append(m)
    sd = o.modifiers.new('sub', 'SUBSURF'); sd.levels = 1; sd.render_levels = 1
    return o

def blob(name, loc, size, rot, m, seg=20):
    o = hz.sphere(name, loc, 1.0, m, scale=size, seg=seg)
    o.rotation_euler = rot
    o.data.shade_smooth()
    return o


def bob_shell(name, hb, r, hh, S, m, nu=96, nv=30, length=0.02, brow_f=0.86, flare_k=0.13, ridge_k=0.11, sweep_k=0.1, cut_top=None, keep_front=True):
    """chin-length bob as a parametric shell around the R6 head (theta 0 = front)"""
    top = hb + hh
    brow = hb + hh * brow_f
    bm = bmesh.new()
    grid = []
    for j in range(nv + 1):
        s_ = j / nv
        row = []
        for i in range(nu):
            th = -math.pi + 2 * math.pi * i / nu
            fr = max(0.0, math.cos(th)) ** 1.6 if abs(th) < R(85) else 0.0      # 1 at the front
            sweep = (th / R(70)) * sweep_k * hh                                       # fringe edge rises to her left
            z_end = (hb + length * hh - 0.05 * S * abs(math.sin(th * 9))) * (1 - fr) + \
                    (brow + sweep - 0.045 * hh * abs(math.sin(th * 5.5))) * fr
            if s_ < 0.3:
                a = s_ / 0.3 * math.pi / 2
                rho = r * 1.08 * math.sin(a)
                z = top - hh * 0.28 + (hh * 0.28 + 0.13 * S) * math.cos(a)
            else:
                k = (s_ - 0.3) / 0.7
                z = (top - hh * 0.28) + (z_end - (top - hh * 0.28)) * k
                ridge = ridge_k * abs(math.sin(th * 6.5)) ** 0.5 * k ** 0.7
                flare = flare_k * k ** 1.6 - (0.07 * ((k - 0.88) / 0.12) if k > 0.88 else 0.0)
                rho = r * (1.08 + (flare + ridge) * (1 - fr) - 0.03 * fr + 0.03 * fr * k)
            row.append(bm.verts.new((rho * math.sin(th), -rho * math.cos(th), z)))
        grid.append(row)
    for j in range(nv):
        for i in range(nu):
            bm.faces.new((grid[j][i], grid[j][(i + 1) % nu], grid[j + 1][(i + 1) % nu], grid[j + 1][i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    if cut_top is not None or not keep_front:
        kill = []
        for v in bm.verts:
            th = math.atan2(v.co.x, -v.co.y)
            if cut_top is not None and v.co.z > hb + hh * cut_top:
                kill.append(v)
            elif not keep_front and abs(th) < R(62) and v.co.z > hb + hh * 0.3:
                kill.append(v)
        bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = hz._obj(name, bm, smooth=True)
    o.data.materials.append(m)
    so = o.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.07 * S; so.offset = 1.0
    sd = o.modifiers.new('sub', 'SUBSURF'); sd.levels = 1; sd.render_levels = 2
    return o



# ------------------------------------------------------------------ layered hair: chunky separated locks (UGC-style)
def _cyl(th, rho, z):
    return Vector((rho * math.sin(th), -rho * math.cos(th), z))

def hair_locks(name, specs, m, center, NS=14, NM=12, tip=0.015):
    """specs: list of (P0, P1, P2, width, thick) with P = (theta_deg, rho, z) in rig space (theta 0 = face front).
    Each lock is a quadratic-bezier tube with a flattened, tapering cross-section and a POINTED tip (v3).
    Writes point attributes for the hair shader: hu = root 0 -> tip 1, hv = position around the lock 0..1
    (strand grooves follow each lock), hid = per-lock random 0..1 (clump tone variation)."""
    bm = bmesh.new()
    L_hu = bm.verts.layers.float.new('hu'); L_hv = bm.verts.layers.float.new('hv'); L_id = bm.verts.layers.float.new('hid')
    for li, (a, b, c, w, t) in enumerate(specs):
        A_, B_, C_ = [_cyl(R(p[0]), p[1], p[2]) for p in (a, b, c)]
        pts = [(1 - u) ** 2 * A_ + 2 * (1 - u) * u * B_ + u * u * C_ for u in [k / (NS - 1) for k in range(NS)]]
        rid = (math.sin(li * 91.7 + w * 13.1) * 43758.5453) % 1.0
        rings = []
        for k, P_ in enumerate(pts):
            u = k / (NS - 1)
            T_ = (pts[min(k + 1, NS - 1)] - pts[max(k - 1, 0)]).normalized()
            out = (P_ - Vector(center)); out.z *= 0.6; out = out.normalized()
            Wd = T_.cross(out).normalized(); Th = Wd.cross(T_).normalized()
            ww = w * (0.8 + 0.4 * math.sin(math.pi * min(1.0, u * 1.1))) * (1 - u ** 3.0) + w * tip
            tt = t * (1 - 0.75 * u ** 1.8) + t * tip
            ring = []
            for j in range(NM):
                ph = 2 * math.pi * j / NM
                cz = math.sin(ph); cz = cz if cz > 0 else cz * 0.45          # leaf section: flat on the scalp side
                v_ = bm.verts.new(P_ + Wd * (math.cos(ph) * ww * 0.5) + Th * (cz * tt * 0.5))
                v_[L_hu] = u; v_[L_hv] = j / NM; v_[L_id] = rid
                ring.append(v_)
            rings.append(ring)
        for k in range(NS - 1):
            for j in range(NM):
                bm.faces.new((rings[k][j], rings[k][(j + 1) % NM], rings[k + 1][(j + 1) % NM], rings[k + 1][j]))
        for ring, rev, uu in ((rings[0], True, 0.0), (rings[-1], False, 1.0)):
            cv = bm.verts.new(sum((v.co for v in ring), Vector()) / NM)
            cv[L_hu] = uu; cv[L_hv] = 0.0; cv[L_id] = rid
            for j in range(NM):
                q = (ring[j], ring[(j + 1) % NM], cv)
                bm.faces.new(q[::-1] if rev else q)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = hz._obj(name, bm, smooth=True)
    o.data.materials.append(m)
    sd = o.modifiers.new('sub', 'SUBSURF'); sd.levels = 1; sd.render_levels = 2
    return o

def fine_layer(specs, k=2, spread=7.0, wk=0.42, tk=0.6, out=1.035, seed=0):
    """v3 layered hair: k thinner locks riding on each lock (offset sideways, a bit further out, varied length),
    so every big clump breaks into separated strands at its edges and tips."""
    L = []
    for i, (a, b, c, w, t) in enumerate(specs):
        for j in range(k):
            sgn = -1 if j % 2 == 0 else 1
            v = _var(i * 7 + j * 3 + seed, 1.7)
            d_ = sgn * spread * (0.6 + 0.4 * abs(v))
            ln = 1.0 + 0.1 * v                                  # some tips longer, some shorter
            L.append(((a[0] + d_ * 0.4, a[1] * out, a[2]),
                      (b[0] + d_, b[1] * out, b[2]),
                      (c[0] + d_ * 1.2 + 3 * v, c[1] * out, b[2] + (c[2] - b[2]) * ln), w * wk, t * tk))
    return L

def flyaways(specs, every=5, wk=0.12, tk=0.3):
    """a few very thin strands peeling off the outer locks (breaks the moulded silhouette)"""
    L = []
    for i, (a, b, c, w, t) in enumerate(specs[::every]):
        v = _var(i, 9.1)
        L.append(((b[0], b[1], b[2]), (b[0] + 8 * v, b[1] * 1.12, (b[2] + c[2]) / 2),
                  (c[0] + 14 * v, c[1] * 1.16, c[2] + 0.02 * abs(v)), w * wk, t * tk))
    return L

def _var(i, k=1.0):
    """deterministic per-lock variation in -1..1"""
    return math.sin(i * 12.9898 * k + 78.233) * 0.5 + math.sin(i * 4.1 + 1.3 * k) * 0.5

def scalp_cover(r, hb, hh, line, n=22, part=(0.0, 0.0), lift=None, wk=1.7, th_k=0.17, out=1.12, flow=0.0):
    """v3: wide overlapping clumps radiating from the crown over the whole scalp, ending at the hairline.
    line(phi) -> hairline z; lift(phi) -> extra crown height (quiff); flow = sideways sweep in degrees at the tips."""
    top = hb + hh
    L = []
    for i in range(n):
        phi = -180 + 360 * (i + 0.5) / n
        v = _var(i, 2.3)
        z_end = line(phi)
        lf = lift(phi) if lift else 0.0
        arc = 2 * math.pi * r * 0.95 / n
        L.append(((phi + part[0], r * (0.12 + part[1]), top + 0.1 * hh + lf * 0.5),
                  (phi + flow * 0.4 + 2 * v, r * 1.28, top + 0.04 * hh + lf),
                  (phi + flow + 3 * v, r * out, z_end + 0.03 * hh * v), arc * wk, r * th_k))
    return L

def _hairline(front, side, back, fw=55):
    """hairline height per direction (0 = face), smooth between front / side (90) / back (180)"""
    def f(phi):
        a = abs(((phi + 180) % 360) - 180)
        if a <= fw: return front
        if a <= 100: k = (a - fw) / (100 - fw); return front + (side - front) * (k * k * (3 - 2 * k))
        k = (a - 100) / 80; return side + (back - side) * (k * k * (3 - 2 * k))
    return f

def style_specs(style, r, hb, hh):
    top = hb + hh
    L = []
    if style == 'bob':
        L += scalp_cover(r, hb, hh, _hairline(hb + hh * 0.86, hb + hh * 0.62, hb + hh * 0.55), n=20, part=(8, 0.05), flow=6)
        for layer, (n, off, ln, rr) in enumerate(((12, 0.0, 0.0, 1.18), (11, 0.5, 0.14, 1.28))):
            for i in range(n):
                th = 48 + (264 * (i + off) / (n - 1 + off))
                if th > 312: continue
                v = _var(i + layer * 31)
                tip = hb + hh * (0.0 + ln + 0.05 * v)
                L.append(((th * 0.5 + 90, r * 0.35, top + 0.06 * hh),
                          (th + 3 * v, r * (rr + 0.08), hb + hh * 0.7),
                          (th + 6 + 5 * v, r * (rr - 0.08), tip), r * (0.8 - 0.08 * layer), r * 0.2))
        for i, th in enumerate(range(-60, 61, 15)):      # side-swept fringe: wide locks down to the brow, tips rise to her left
            v = _var(i, 2.0)
            L.append(((th * 0.3 - 10, r * 0.2, top + 0.1 * hh), (th + 4, r * 1.24, hb + hh * 1.04),
                      (th + 16 + 3 * v, r * 1.14, hb + hh * (0.8 + 0.001 * (th + 60) + 0.015 * v)), r * 0.6, r * 0.19))
    elif style == 'bun':
        L += scalp_cover(r, hb, hh, _hairline(hb + hh * 0.9, hb + hh * 0.6, hb + hh * 0.5), n=20, part=(0, 0.0), th_k=0.14, out=1.1)
        for i in range(18):                              # swept back from the hairline to the bun
            th = -150 + 300 * i / 17
            L.append(((th, r * 1.14, hb + hh * (0.88 if abs(th) < 70 else 0.6)), (th * 0.55, r * 1.16, top + 0.1 * hh),
                      (180 + th * 0.08, r * 0.78, top - 0.02 * hh), r * 0.56, r * 0.15))
        for sx in (-1, 1):                               # face-framing strands
            L.append(((sx * 52, r * 1.14, hb + hh * 0.95), (sx * 62, r * 1.22, hb + hh * 0.6), (sx * 60, r * 1.16, hb + hh * 0.18), r * 0.3, r * 0.13))
    elif style == 'short':
        q = lambda phi: 0.2 * hh * max(0.0, math.cos(R(phi))) ** 2          # quiff lift at the front
        L += scalp_cover(r, hb, hh, _hairline(hb + hh * 0.9, hb + hh * 0.56, hb + hh * 0.44), n=22, part=(-20, 0.1), lift=q, flow=10, out=1.14)
        for i in range(16):                               # short layered sides/back with tips flicking out
            th = 50 + 260 * i / 15
            v = _var(i, 3.0)
            L.append(((th * 0.5 + 90, r * 0.5, top + 0.04 * hh), (th, r * 1.2, hb + hh * 0.8), (th + 6 * v, r * 1.16, hb + hh * (0.46 + 0.05 * v)), r * 0.58, r * 0.15))
        for i, th in enumerate(range(-45, 46, 15)):      # quiff: forward and up
            L.append(((th * 0.4, r * 0.35, top + 0.08 * hh), (th, r * 1.0, top + 0.26 * hh), (th + 14, r * 1.24, top + 0.04 * hh - 0.04 * hh * (i % 2)), r * 0.52, r * 0.18))
    elif style == 'ring':
        for i in range(15):                              # grey tufts: bushy over the ears, thin at the back, uneven ends
            th = 70 + 220 * i / 14
            side = abs(math.sin(R(th)))                  # 1 over the ears, 0 at the back
            v = _var(i, 5.0)
            L.append(((th, r * 1.02, hb + hh * (0.7 + 0.04 * v)), (th + 5 * v, r * (1.12 + 0.14 * side), hb + hh * 0.56),
                      (th + 10 * v, r * (1.08 + 0.12 * side), hb + hh * (0.3 + 0.08 * v + 0.06 * (1 - side))), r * (0.42 + 0.18 * side), r * (0.13 + 0.06 * side)))
    return L

# ------------------------------------------------------------------ designs
DESIGNS = {
    'kid':   dict(skin=(0.86, 0.56, 0.36), hair=(0.13, 0.055, 0.025), style='bob', clip=(0.8, 0.06, 0.08), iris_face='kid', scale=0.92),
    'mom':   dict(skin=(0.8, 0.5, 0.32), hair=(0.2, 0.06, 0.018), style='bun', iris_face='mom', scale=1.12, earrings=True),
    'dad':   dict(skin=(0.6, 0.36, 0.2), hair=(0.035, 0.022, 0.014), style='short', iris_face='dad', scale=1.16, watch=True),
    'pell':  dict(skin=(0.82, 0.56, 0.42), hair=(0.4, 0.4, 0.42), style='ring', iris_face='pell', scale=1.12),
    'guest': dict(skin=(0.8, 0.79, 0.8), hair=(0.02, 0.02, 0.025), style='hat', iris_face='guest', scale=1.38, arm_k=1.3, fingers=True, hunch=True),
}

# joint semantics -> bone local euler. Bones point UP (+Z) with roll 0: local X = world X,
# local Y = world Z, local Z = world -Y.
def _J(name, v):
    fwd, side, twist = v
    if name.startswith(('arm', 'leg')):
        sgn = 1 if name.endswith('_l') else -1
        return (R(-fwd), R(twist), R(side * sgn))
    if name.startswith('fore'):                  # elbow: bend forward/up
        return (R(-fwd), R(twist), 0.0)
    if name.startswith('shin'):                  # knee: bend backward
        return (R(fwd), 0.0, 0.0)
    return (R(fwd), R(twist), R(side))           # head / torso / root: nod, turn left, tilt

BONES_R6 = {'torso': ('root', (0, 0, 2.0), 2.0), 'head': ('torso', (0, 0, 4.0), 1.2),
            'arm_l': ('torso', (1.5, 0, 3.55), 0.5), 'arm_r': ('torso', (-1.5, 0, 3.55), 0.5),
            'leg_l': ('torso', (0.5, 0, 2.0), 0.5), 'leg_r': ('torso', (-0.5, 0, 2.0), 0.5)}
BONES_R15 = dict(BONES_R6, **{'fore_l': ('arm_l', (1.5, 0, 2.95), 0.4), 'fore_r': ('arm_r', (-1.5, 0, 2.95), 0.4),
                             'shin_l': ('leg_l', (0.5, 0, 1.0), 0.4), 'shin_r': ('leg_r', (-0.5, 0, 1.0), 0.4)})

class Avatar:
    def __init__(self, name, design='kid', loc=(0, 0, 0), rot_z=0.0, variant='R6', scale=1.0, face_style=None, holds=None, look='cinema', **ov):
        self.name, self.variant, self.look = name, variant, look
        if look == 'game' and face_style is None:
            face_style = 'game'
        d = dict(DESIGNS[design], **ov); self.d = d
        tex_prefix = ov.get('tex', design)
        S = STUD * scale * d.get('scale', 1.0); self.S = S
        bev = {'R6': 0.035, 'R6C': 0.09, 'R15': 0.14}[variant]
        if look == 'game':
            bev = 0.03          # v4 game look: near-sharp box limbs like the real avatar parts (0.09 reads as a soft toy)
        style = face_style or ('classic' if variant == 'R6' else 'expressive')
        # armature
        ad = D.armatures.new(name + '_rig'); ad.display_type = 'STICK'
        arm = D.objects.new(name, ad); hz.link(arm)
        arm.location = loc; arm.rotation_euler = (0, 0, rot_z)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode='EDIT')
        eb = ad.edit_bones
        rb = eb.new('root'); rb.head = (0, 0, 0); rb.tail = (0, 0, 0.5 * S)
        bones = BONES_R15 if variant == 'R15' else BONES_R6
        for bn, (par, hd, ln) in bones.items():
            b = eb.new(bn); b.head = Vector(hd) * S; b.tail = Vector(hd) * S + Vector((0, 0, ln * S)); b.roll = 0
            b.parent = eb[par]; b.use_connect = False
        bpy.ops.object.mode_set(mode='OBJECT')
        self.arm = arm
        for pb in arm.pose.bones:
            pb.rotation_mode = 'XYZ'
        tex = lambda p: os.path.join(ASSETS, '%s_%s.png' % (tex_prefix, p))
        mt = cloth_mat(name + '_torso', tex('torso')); ma = cloth_mat(name + '_arm', tex('arm')); ml = cloth_mat(name + '_leg', tex('leg'), sheen=0.1)
        if d['iris_face']:
            self.mhead = head_mat(name + '_head', d['skin'], os.path.join(ASSETS, '%s_face_%s.png' % (d['iris_face'], style)))
        else:
            self.mhead = hz.mat(name + '_head', d['skin'], 0.35, coat=0.3)
        self.parts = {}
        def add(o, bone):
            o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = bone
            bb = ad.bones[bone]
            P = arm.matrix_world @ bb.matrix_local @ Matrix.Translation((0, bb.length, 0))
            mw = arm.matrix_world.copy()
            o.matrix_parent_inverse = P.inverted() @ mw
            self.parts[o.name] = o
            return o
        e = 0.004 * S / STUD
        add(box_part(name + '_torso', 'torso', -1 * S, 1 * S, -0.5 * S, 0.5 * S, 2 * S, 4 * S, mt, bev * S), 'torso')
        for sd, sx in (('l', 1), ('r', -1)):
            x0, x1 = (1 + 0.0) * S * sx, 2 * S * sx
            xa, xb = min(x0, x1), max(x0, x1)
            lx0, lx1 = sorted((0.0 * sx, 1 * S * sx))
            if variant == 'R15':
                g = 0.03 * S
                add(box_part(f'{name}_uarm_{sd}', 'arm', xa + e, xb - e, -0.5 * S, 0.5 * S, 3.0 * S + g, 4 * S, ma, bev * S, zr=(2 * S, 4 * S)), 'arm_' + sd)
                add(box_part(f'{name}_farm_{sd}', 'arm', xa + 0.04 * S, xb - 0.04 * S, -0.46 * S, 0.46 * S, 2.0 * S, 3.0 * S - g, ma, bev * S, zr=(2 * S, 4 * S), xr=(xa, xb)), 'fore_' + sd)
                add(box_part(f'{name}_uleg_{sd}', 'leg', lx0 + e, lx1 - e, -0.5 * S, 0.5 * S, 1.0 * S + g, 2 * S, ml, bev * S, zr=(0, 2 * S)), 'leg_' + sd)
                add(box_part(f'{name}_lleg_{sd}', 'leg', lx0 + 0.03 * S, lx1 - 0.03 * S, -0.48 * S, 0.48 * S, 0.0, 1.0 * S - g, ml, bev * S, zr=(0, 2 * S), xr=(lx0, lx1)), 'shin_' + sd)
            else:
                ak = d.get('arm_k', 1.0)
                add(box_part(f'{name}_arm_{sd}', 'arm', xa + e, xb - e, -0.5 * S, 0.5 * S, 4 * S - 2 * S * ak, 4 * S, ma, bev * S), 'arm_' + sd)
                if d.get('fingers'):          # long pale fingers out of the sleeve, slightly curled
                    fm = hz.mat(name + '_fingm', d['skin'], 0.4, coat=0.2)
                    cx_ = (xa + xb) / 2; z0 = 4 * S - 2 * S * ak
                    for k, (fx, fy, ln) in enumerate(((-0.3, -0.3, 0.72), (-0.1, -0.32, 0.84), (0.1, -0.3, 0.8), (0.3, -0.26, 0.68), (0.0, 0.3, 0.45))):
                        x_ = cx_ + fx * S
                        a1 = hz.cyl(f'{name}_f{sd}{k}a', (x_, fy * S, z0 - ln * 0.25 * S), 0.07 * S, ln * 0.5 * S, fm, verts=10)
                        a2 = hz.cyl(f'{name}_f{sd}{k}b', (x_, fy * S - 0.06 * S, z0 - ln * 0.7 * S), 0.06 * S, ln * 0.46 * S, fm, verts=10, rot=(R(-16), 0, 0))
                        tip = hz.sphere(f'{name}_f{sd}{k}c', (x_, fy * S - 0.13 * S, z0 - ln * 0.93 * S), 0.065 * S, fm)
                        for o_ in (a1, a2, tip):
                            add(o_, 'arm_' + sd)
                add(box_part(f'{name}_leg_{sd}', 'leg', lx0 + e, lx1 - e, -0.5 * S, 0.5 * S, 0, 2 * S, ml, bev * S), 'leg_' + sd)
        hrad, hh = 0.62 * S, 1.22 * S
        hd = head_mesh(name + '_head', hrad, hh, 0.22 * S if variant != 'R6' else 0.16 * S, self.mhead)
        hd.location = (0, 0, 3.98 * S)
        add(hd, 'head')
        self.hb = 3.98 * S; self.hrad, self.hh = hrad, hh
        self._hair(d, variant)
        if d.get('accessories', True) and variant != 'R15':
            self._accessories(d, tex_prefix, add)
        if look == 'game':
            self._game_materials()
        if holds:
            holds.parent = arm; holds.parent_type = 'BONE'; holds.parent_bone = 'torso'
        self._face_cell = self.mhead.node_tree.nodes.get('cell')
        if self._face_cell:
            self.face(1, 'neutral')

    def _game_materials(self):
        """v4 game look: plastic-matte skin (no coat, no subsurface glow), matte hair, flat fabric (no sheen),
        softer bump - the clean 'smooth plastic' read of the reference frames instead of a glossy toy"""
        seen = set()
        for o in self._members():
            for ms in getattr(o, 'material_slots', []):
                m = ms.material
                if not m or m.name in seen or not m.use_nodes:
                    continue
                seen.add(m.name)
                for n in m.node_tree.nodes:
                    if n.type == 'BSDF_PRINCIPLED':
                        for k, v in (('Coat Weight', 0.0), ('Subsurface Weight', 0.0), ('Sheen Weight', 0.0)):
                            if k in n.inputs: n.inputs[k].default_value = v
                        r = n.inputs['Roughness']
                        if not r.is_linked: r.default_value = max(r.default_value, 0.55)
                        if 'Specular IOR Level' in n.inputs: n.inputs['Specular IOR Level'].default_value = 0.35
                    if n.type == 'BUMP':
                        n.inputs['Strength'].default_value *= 0.5

    def _members(self):
        out, st = [], [self.arm]
        while st:
            o = st.pop(); out.append(o); st.extend(o.children)
        return [o for o in out if o.type != 'LIGHT']

    def _local_light(self, nm, kind, loc, target, energy, col, size):
        """light in avatar-local coords, parented to the head bone, aimed at target (local)"""
        o = hz.light(kind, nm, (0, 0, 0), energy, col, size=size)
        dvec = Vector(target) - Vector(loc)
        o.matrix_basis = Matrix.Translation(Vector(loc)) @ dvec.to_track_quat('-Z', 'Y').to_matrix().to_4x4()
        bb = self.arm.data.bones['head']
        o.parent = self.arm; o.parent_type = 'BONE'; o.parent_bone = 'head'
        P = self.arm.matrix_world @ bb.matrix_local @ Matrix.Translation((0, bb.length, 0))
        o.matrix_parent_inverse = P.inverted() @ self.arm.matrix_world
        o.data.use_shadow = False
        return o

    def face_light(self, key=4.0, rim=24.0, kcol=(0.92, 0.9, 1.0), rcol=(0.55, 0.65, 1.0), side=1, fill_side=None):
        """v3 night-visible faces: a soft area key 30 deg off-axis in front of the face + a rim behind the
        shoulder, both parented to the head and LIGHT-LINKED to this character only (sets stay dark).
        key/rim are watts; key(t, energy) them per shot with hz.key_energy if needed."""
        S, hb, hh = self.S, self.hb, self.hh
        col = D.collections.new(self.name + '_recv')
        for o in self._members():
            col.objects.link(o)
        hc = (0, 0, hb + hh * 0.5)
        L = []
        if key:
            k = self._local_light(self.name + '_fkey', 'AREA', (side * 1.8 * S, -4.2 * S, hb + hh * 1.3), hc, key, kcol, 2.4 * S)
            L.append(k)
        if rim:
            r = self._local_light(self.name + '_frim', 'AREA', (-side * 2.6 * S, 3.4 * S, hb + hh * 1.5), (0, 0, hb), rim, rcol, 1.6 * S)
            L.append(r)
        for o in L:
            o.light_linking.receiver_collection = col
        self.flights = L
        return L

    def contact_shadow(self, strength=0.55, radius=1.5):
        """v3 soft contact shadow: a transparent radial-gradient disc under the feet, parented to root
        (follows gait); invisible to rays except camera, casts nothing."""
        S = self.S
        m = D.materials.new(self.name + '_csh'); m.use_nodes = True
        n, l = m.node_tree.nodes, m.node_tree.links
        for x in list(n): n.remove(x)
        out = n.new('ShaderNodeOutputMaterial'); mix = n.new('ShaderNodeMixShader')
        tr = n.new('ShaderNodeBsdfTransparent'); df = n.new('ShaderNodeBsdfDiffuse'); df.inputs['Color'].default_value = (0, 0, 0, 1)
        tc = n.new('ShaderNodeTexCoord'); gr = n.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
        Rm = radius * S
        mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0 / Rm, 1.25 / Rm, 1.0)
        l.new(tc.outputs['Object'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], gr.inputs['Vector'])
        pw = n.new('ShaderNodeMath'); pw.operation = 'POWER'; l.new(gr.outputs['Fac'], pw.inputs[0]); pw.inputs[1].default_value = 1.8
        mu = n.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; l.new(pw.outputs[0], mu.inputs[0]); mu.inputs[1].default_value = strength
        l.new(mu.outputs[0], mix.inputs['Fac']); l.new(tr.outputs[0], mix.inputs[1]); l.new(df.outputs[0], mix.inputs[2])
        l.new(mix.outputs[0], out.inputs['Surface'])
        o = hz.plane(self.name + '_csh', (0, 0, 0.004), (2 * Rm, 2 * Rm), m)
        o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; o.visible_transmission = False
        o.parent = self.arm; o.parent_type = 'BONE'; o.parent_bone = 'root'
        bb = self.arm.data.bones['root']
        P = self.arm.matrix_world @ bb.matrix_local @ Matrix.Translation((0, bb.length, 0))
        o.matrix_parent_inverse = P.inverted() @ self.arm.matrix_world
        self.csh = o
        return o

    def _accessories(self, d, tex, add):
        """v3 3D accessories that break the box silhouette: hoodie hood + drawstrings, sneaker/shoe soles,
        wristwatch (watch=True), earrings (earrings=True). Colours come from the texture's accent.json."""
        S, nm = self.S, self.name
        acc = accent(tex)
        if 'hood' in acc and d.get('hood', True):
            hc = acc['hood']
            hm = hz.mat(nm + '_hoodm', hc, 0.8)
            hm.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = 0.35
            pts = []
            for k in range(25):                       # rolled hood collar: front-left shoulder -> over the back -> front-right
                th = R(-118 + 236 * k / 24)            # 0 = back (+y)
                back = math.cos(th) ** 2 if abs(th) < R(90) else 0.0
                pts.append((0.78 * S * math.sin(th), 0.6 * S * math.cos(th) + 0.1 * S * back, 4.08 * S - 0.16 * S * back))
            add(tube(nm + '_hood', pts, 0.17 * S, hm, nseg=14, taper=lambda u: 0.55 + 0.45 * math.sin(math.pi * u) ** 0.5, flat=0.8), 'torso')
            pouch = blob(nm + '_hoodp', (0, 0.62 * S, 3.62 * S), (0.52 * S, 0.14 * S, 0.36 * S), (R(-8), 0, 0), hm, seg=20)
            add(pouch, 'torso')
            sm = hz.mat(nm + '_strm', acc.get('string', (0.85, 0.85, 0.83)), 0.6)
            am = hz.mat(nm + '_aglm', (0.55, 0.56, 0.58), 0.3, metal=1)
            for sx, ln in ((-1, 0.6), (1, 0.52)):
                x0 = sx * 0.17 * S
                cord = [(x0, -0.56 * S, 4.0 * S), (x0 + sx * 0.01 * S, -0.6 * S, 3.8 * S), (x0 + sx * 0.02 * S, -0.6 * S, (4.0 - ln) * S)]
                add(tube(nm + '_cord%d' % (sx + 1), cord, 0.028 * S, sm, nseg=8), 'torso')
                add(hz.cyl(nm + '_agl%d' % (sx + 1), (x0 + sx * 0.02 * S, -0.6 * S, (3.96 - ln) * S), 0.034 * S, 0.09 * S, am, verts=10), 'torso')
        if 'sole' in acc and d.get('soles', True):
            so = hz.mat(nm + '_solem', acc['sole'], 0.55)
            sh = hz.mat(nm + '_shoem', acc.get('shoe', acc['sole']), 0.45, coat=0.2)
            for sd, sx in (('l', 1), ('r', -1)):
                lx0, lx1 = sorted((0.0, 1 * S * sx))
                cx = (lx0 + lx1) / 2
                add(hz.cube(f'{nm}_sole_{sd}', (cx, -0.05 * S, 0.035 * S), (1.03 * S, 1.1 * S, 0.07 * S), so, bevel=0.025 * S), 'leg_' + sd)
                add(hz.cube(f'{nm}_toe_{sd}', (cx, -0.5 * S, 0.15 * S), (0.96 * S, 0.16 * S, 0.2 * S), sh, bevel=0.06 * S), 'leg_' + sd)
        if d.get('watch'):
            wm = hz.mat(nm + '_watchm', (0.05, 0.05, 0.06), 0.4)
            fm_ = hz.mat(nm + '_watchf', (0.75, 0.68, 0.45), 0.25, metal=1)
            ak = d.get('arm_k', 1.0); z_ = 4 * S - 2 * S * ak + 0.48 * S
            add(hz.cube(nm + '_strap', (1.5 * S, 0, z_), (1.06 * S, 1.06 * S, 0.14 * S), wm, bevel=0.02 * S), 'arm_l')
            add(hz.cyl(nm + '_wface', (1.5 * S, -0.54 * S, z_), 0.1 * S, 0.035 * S, fm_, rot=(R(90), 0, 0), verts=20), 'arm_l')
        if d.get('earrings'):
            em = hz.mat(nm + '_earm', (0.9, 0.7, 0.3), 0.2, metal=1)
            for sx in (-1, 1):
                add(hz.sphere(nm + '_ear%d' % (sx + 1), (sx * 0.64 * S, 0.02 * S, self.hb + self.hh * 0.42), 0.055 * S, em), 'head')

    def _hair(self, d, variant):
        S, hb, r, hh = self.S, self.hb, self.hrad, self.hh
        hm = hair_mat(self.name + '_hairm', d['hair'])
        top = hb + hh
        objs = []
        if variant == 'R6':        # classic chunky helmet hair
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1.0)
            for v in list(bm.verts):
                v.co.x *= r * 1.12; v.co.y *= r * 1.12; v.co.z *= hh * 0.62
            kill = [v for v in bm.verts if (v.co.z < 0.05 * S and v.co.y < -0.2 * S) or v.co.z < -0.55 * S]
            bmesh.ops.delete(bm, geom=kill, context='VERTS')
            o = hz._obj(self.name + '_hair', bm, (0, 0, hb + hh * 0.62), smooth=True); o.data.materials.append(hm)
            so = o.modifiers.new('sol', 'SOLIDIFY'); so.thickness = 0.06 * S
            objs.append(o)
        elif d['style'] in ('bob', 'bun', 'short', 'ring'):   # base cap (no gaps) + layered locks (silhouette, depth)
            C_ = (0, 0, hb + hh * 0.55)
            # v3: the under-cap always ends ABOVE the clump tips (front +0.06 hh, back +0.1 hh) so no dark band shows
            cap = dict(bob=dict(length=0.64, flare_k=0.0, ridge_k=0.0, brow_f=0.93),
                       bun=dict(length=0.62, flare_k=0.0, ridge_k=0.0, brow_f=0.97, sweep_k=0.0),
                       short=dict(length=0.56, flare_k=0.0, ridge_k=0.0, brow_f=0.97, sweep_k=0.0),
                       ring=dict(length=0.36, flare_k=0.0, ridge_k=0.0, brow_f=0.93, cut_top=0.74, keep_front=False))[d['style']]
            hm_under = hair_mat(self.name + '_underm', tuple(c * 0.72 for c in d['hair']), shine=0.0)   # v3: dark under-layer = depth between clumps
            base = bob_shell(self.name + '_hair', hb, r * 0.92, hh, S, hm_under, **cap)
            objs.append(base)
            hm2 = hair_mat(self.name + '_lockm', tuple(min(1, c * 1.12) for c in d['hair']), streak=True)
            sp = style_specs(d['style'], r, hb, hh)
            objs.append(hair_locks(self.name + '_locks', sp, hm2, C_))
            if d.get('hair_detail', True):     # v3: finer second layer + flyaways = detailed layered UGC hair
                fk = dict(bob=1, bun=1, short=1, ring=1)[d['style']]
                objs.append(hair_locks(self.name + '_fine', fine_layer(sp[-24:], k=fk, wk=0.55, tk=0.7, seed=len(self.name)), hm2, C_, NS=12, NM=10))
            if d['style'] == 'bob':
                objs.append(hz.cube(self.name + '_clip', (r * 0.84, -r * 0.7, hb + hh * 0.9), (0.34 * S, 0.11 * S, 0.12 * S),
                                    hz.mat(self.name + '_clipm', d['clip'], 0.3, coat=0.6), bevel=0.02 * S, rot=(0, R(-22), R(40))))
            if d['style'] == 'bun':
                objs.append(blob(self.name + '_bun', (0, r * 0.74, hb + hh * 1.0), (0.38 * S, 0.36 * S, 0.34 * S), (R(-20), 0, 0), hm2, seg=24))
                tw = hz.cyl(self.name + '_twist', (0, r * 0.74, hb + hh * 1.0), 0.3 * S, 0.5 * S, hm, rot=(R(70), 0, 0)); objs.append(tw)
                objs.append(hz.cyl(self.name + '_tie', (0, r * 0.55, hb + hh * 0.95), 0.22 * S, 0.06 * S,
                                   hz.mat(self.name + '_tiem', (0.5, 0.08, 0.1), 0.4), rot=(R(70), 0, 0)))
        elif d['style'] == 'hat':   # dark brimmed hat, no hair
            hmat = hz.mat(self.name + '_hatm', d['hair'], 0.55, sheen=0.4) if 'sheen' in hz.mat.__code__.co_varnames else hz.mat(self.name + '_hatm', d['hair'], 0.55)
            objs.append(hz.cyl(self.name + '_crown', (0, 0, top + 0.26 * S), r * 0.98, 0.56 * S, hmat, verts=40))
            objs.append(hz.cyl(self.name + '_brim', (0, 0, top + 0.01 * S), r * 1.65, 0.05 * S, hmat, verts=48))
            objs.append(hz.cyl(self.name + '_band', (0, 0, top + 0.08 * S), r * 1.0, 0.1 * S, hz.mat(self.name + '_bandm', (0.06, 0.01, 0.01), 0.5), verts=40))
        bb = self.arm.data.bones['head']
        P = self.arm.matrix_world @ bb.matrix_local @ Matrix.Translation((0, bb.length, 0))
        for o in objs:
            mw = o.matrix_world.copy() if False else Matrix.LocRotScale(o.location, o.rotation_euler, o.scale)
            o.parent = self.arm; o.parent_type = 'BONE'; o.parent_bone = 'head'
            o.matrix_parent_inverse = P.inverted() @ self.arm.matrix_world
            o.matrix_basis = mw
            self.parts[o.name] = o

    # ---------------------------------------------------------------- animation
    def pose(self, t, interp='BEZIER', **J):
        f = hz.T(t) if isinstance(t, float) else t
        for k, v in J.items():
            pb = self.arm.pose.bones[k]
            pb.rotation_euler = _J(k, v)
            pb.keyframe_insert('rotation_euler', frame=f)
            if interp != 'BEZIER':
                self._interp(self.arm, 'pose.bones["%s"].rotation_euler' % k, f, interp)
            for fc in self.arm.animation_data.action.fcurves if hasattr(self.arm.animation_data.action, 'fcurves') else []:
                pass
        return f

    def face(self, t, expr):
        if not self._face_cell:
            return
        f = hz.T(t) if isinstance(t, float) else t
        LF = layout().get('_face', {'grid': 4, 'expr': EXPR[:16]})
        G, i = LF['grid'], LF['expr'].index(expr)
        self._face_cell.inputs['Location'].default_value = ((i % G) / G, (G - 1 - i // G) / G, 0)
        self._face_cell.inputs['Location'].keyframe_insert('default_value', frame=f)
        for fc in hz._fcurves(self.mhead.node_tree.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'

    def blink(self, t, back='neutral'):
        f = hz.T(t)
        self.face(f, 'blink'); self.face(f + 3, back)

    def talk(self, t0, t1, rest='neutral', a='talk_a', o='talk_o'):
        f, f1, k = hz.T(t0), hz.T(t1), 0
        while f < f1:
            self.face(f, (a, o, rest)[k % 3] if k % 3 != 2 else rest); f += 3 + (k % 2); k += 1
        self.face(f1, rest)

    def _interp(self, ob, path, f, interp):
        ad = ob.animation_data
        if not (ad and ad.action):
            return
        for fc in hz._fcurves(ad.action):
            if fc.data_path == path:
                for kp in fc.keyframe_points:
                    if abs(kp.co[0] - f) < 0.5:
                        kp.interpolation = interp

    def place(self, t, loc=None, rot_z=None, interp='CONSTANT'):
        """teleport/hold (CONSTANT by default: a place never drifts toward the next key); gait() makes the moves"""
        f = hz.T(t) if isinstance(t, float) else t
        if loc is not None:
            self.arm.location = loc; self.arm.keyframe_insert('location', frame=f)
            self._interp(self.arm, 'location', f, interp)
        if rot_z is not None:
            self.arm.rotation_euler = (0, 0, rot_z); self.arm.keyframe_insert('rotation_euler', frame=f)
            self._interp(self.arm, 'rotation_euler', f, interp)

    def walk(self, t0, t1, p0, p1, swing=32, step_s=0.42, arms=True):
        f0, f1 = hz.T(t0), hz.T(t1)
        self.place(f0, Vector(p0)); self.place(f1, Vector(p1))
        n = max(1, int((t1 - t0) / step_s))
        for k in range(n + 1):
            t = t0 + (t1 - t0) * k / n
            s = swing * (1 if k % 2 else -1) * (0 if k in (0, n) else 1)
            J = dict(leg_l=(s, 0, 0), leg_r=(-s, 0, 0))
            if arms:
                J.update(arm_l=(-s * 0.8, 3, 0), arm_r=(s * 0.8, 3, 0))
            self.pose(t, **J)
            if self.variant == 'R15':
                self.pose(t, shin_l=(abs(s) * 0.6 if s < 0 else 4, 0, 0), shin_r=(abs(s) * 0.6 if s > 0 else 4, 0, 0))


# ------------------------------------------------------------------ v2 acting helpers (aim, look, gait, fear)
def _fc_eval(ob, path, idx, f, default):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in hz._fcurves(ad.action):
            if fc.data_path == path and fc.array_index == idx:
                return fc.evaluate(f)
    return default

def _mw_at(av, f):
    ob = av.arm
    loc = Vector([_fc_eval(ob, 'location', i, f, ob.location[i]) for i in range(3)])
    rot = Euler([_fc_eval(ob, 'rotation_euler', i, f, ob.rotation_euler[i]) for i in range(3)], 'XYZ')
    return Matrix.LocRotScale(loc, rot, ob.scale)

def _to_bone_local(v):           # world-aligned rig vector -> bone-local (bones point up, roll 0)
    return Vector((v.x, v.z, -v.y))

def reach(self, t, side, target, interp='BEZIER', twist=0.0):
    """aim a rigid R6 arm so the hand points at a WORLD target (ignores torso pose; keep the torso near neutral)"""
    f = hz.T(t) if isinstance(t, float) else t
    bn = 'arm_' + ('l' if side in ('L', 'l') else 'r')
    mw = _mw_at(self, f)
    b = self.arm.data.bones[bn]
    sh = mw @ b.head_local
    d = (mw.to_3x3().inverted() @ (Vector(target) - sh))
    if d.length < 1e-6:
        return f
    q = Vector((0, -1, 0)).rotation_difference(_to_bone_local(d.normalized()))
    pb = self.arm.pose.bones[bn]
    e = q.to_euler('XYZ'); e.y += R(twist)
    pb.rotation_euler = e
    pb.keyframe_insert('rotation_euler', frame=f)
    return f

def look(self, t, target, tilt=0.0, max_turn=75):
    """turn the head toward a WORLD point (nod + turn), clamped like a neck"""
    f = hz.T(t) if isinstance(t, float) else t
    mw = _mw_at(self, f)
    hd = mw @ (self.arm.data.bones['head'].head_local + Vector((0, 0, self.hh * 0.5)))
    d = mw.to_3x3().inverted() @ (Vector(target) - hd)
    turn = math.degrees(math.atan2(d.x, -d.y))
    nod = -math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))
    turn = max(-max_turn, min(max_turn, turn)); nod = max(-40, min(45, nod))
    return self.pose(f, head=(nod, turn, tilt))

def gait(self, t0, t1, p0, p1, run=False, arms=True, face=None, face_dir=True):
    """walk (or run) with weight: leg/arm swing, a bob on every step, torso counter-twist, a lean when running"""
    swing, step = (58, 0.24) if run else (34, 0.4)
    f0, f1 = hz.T(t0), hz.T(t1)
    self.place(f0 - 1, Vector(p0)); self.place(f0, Vector(p0), interp='LINEAR'); self.place(f1, Vector(p1))
    dv = Vector(p1) - Vector(p0)
    if face_dir and dv.length > 1e-3:          # face the way she walks (turn on the first frame)
        self.place(f0, None, math.atan2(dv.x, -dv.y))
    n = max(2, int(round((t1 - t0) / step)))
    rt = self.arm.pose.bones['root']
    for k in range(n + 1):
        t = t0 + (t1 - t0) * k / n
        s = swing * (1 if k % 2 else -1) * (0 if k in (0, n) else 1)
        J = dict(leg_l=(s, 0, 0), leg_r=(-s, 0, 0), torso=(12 if run and 0 < k < n else 2 if 0 < k < n else 0, s * 0.12, 0))
        if arms:
            J.update(arm_l=(-s * 0.9, 4, 0), arm_r=(s * 0.9, 4, 0))
        self.pose(t, **J)
        self.pose(t, head=(-6 if run and 0 < k < n else 0, -s * 0.1, 0))
        # bob: down at contact, up at passing
        for kk, dz in ((k, 0.0), (k + 0.5, (0.05 if run else 0.025) * self.S / STUD)):
            if kk > n: continue
            tt = t0 + (t1 - t0) * kk / n
            rt.location = (0, dz if 0 < kk < n else 0, 0); rt.keyframe_insert('location', frame=hz.T(tt))
    if face:
        self.face(t0, face)
    return f1

def tremble(self, t0, t1, amp=1.6, arms=True, rate=0.12):
    """fear: small fast head + arm jitters (deterministic)"""
    k, t = 0, t0
    while t < t1:
        a = amp * (1 if k % 2 else -1)
        self.pose(t, head=(_var(k) * amp * 0.5, a * 0.7, _var(k, 2) * amp * 0.4))
        k += 1; t += rate * (0.8 + 0.4 * abs(_var(k, 3)))
    return hz.T(t1)

def recoil(self, t, back=(0, 0.25, 0), face='shock'):
    """flinch: snap the head back, arms up to the chest, a step back (anticipation of 2 f, overshoot)"""
    f = hz.T(t)
    self.pose(f - 2, head=(4, 0, 0), arm_l=(10, 4, 0), arm_r=(10, 4, 0), torso=(2, 0, 0))
    self.pose(f + 3, head=(-18, 0, 0), arm_l=(70, -18, 0), arm_r=(70, -18, 0), torso=(-10, 0, 0))
    self.pose(f + 9, head=(-10, 0, 0), arm_l=(58, -12, 0), arm_r=(58, -12, 0), torso=(-6, 0, 0))
    self.face(f, face)
    return f

Avatar.reach = reach; Avatar.look = look; Avatar.gait = gait; Avatar.tremble = tremble; Avatar.recoil = recoil


def hold(self, o, side='R', offset=(0, 0, 0), rot=(0, 0, 0)):
    """parent a prop to a hand: offset is in the rig's rest space from the bottom of the arm (hand)"""
    bn = 'arm_' + ('l' if side in ('L', 'l') else 'r')
    sx = 1 if bn.endswith('l') else -1
    ak = self.d.get('arm_k', 1.0)
    hand = Vector((sx * 1.5 * self.S, 0, (4 - 2 * ak) * self.S + 0.15 * self.S)) + Vector(offset)
    bb = self.arm.data.bones[bn]
    P = self.arm.matrix_world @ bb.matrix_local @ Matrix.Translation((0, bb.length, 0))
    o.parent = self.arm; o.parent_type = 'BONE'; o.parent_bone = bn
    o.matrix_parent_inverse = P.inverted() @ self.arm.matrix_world
    o.matrix_basis = Matrix.LocRotScale(hand, Euler(rot), o.scale)
    return o

def hug(self, o, t=None, height=3.05, fwd=0.13, arms=(32, -14, 0)):
    """hold a plush (Boo) against the chest: parented to the torso, both arms around it"""
    bb = self.arm.data.bones['torso']
    P = self.arm.matrix_world @ bb.matrix_local @ Matrix.Translation((0, bb.length, 0))
    o.parent = self.arm; o.parent_type = 'BONE'; o.parent_bone = 'torso'
    o.matrix_parent_inverse = P.inverted() @ self.arm.matrix_world
    o.location = (0, -(0.5 * self.S + fwd), height * self.S)          # rig rest space: chest height, just in front
    o.rotation_euler = (0, 0, 0)
    if t is not None:
        self.pose(t, arm_l=arms, arm_r=arms)
    return o

Avatar.hold = hold; Avatar.hug = hug


# ------------------------------------------------------------------ v3 natural motion + framing QC (owner brief 2026-12-30)
def idle(self, t0, t1, amp=1.0, seed=0, shift=True, arms=True):
    """living hold: 3.6 s breathing cycle (torso pitch + shoulders), a slow weight shift hip to hip with the
    opposite knee easing, small head drift. Eased (BEZIER) keys; layer reach/look/face on top afterwards."""
    k, t = 0, float(t0)
    while t <= t1 + 1e-6:
        b = math.sin(2 * math.pi * (t - t0) / 3.6 + seed)
        w = math.sin(2 * math.pi * (t - t0) / 7.0 + seed * 1.7) if shift else 0.0
        J = dict(torso=(1.2 * amp * b, 0, 1.4 * amp * w),
                 arm_l=(3 * amp * b + 3, 3 + 1.5 * amp * b, 0), arm_r=(3 * amp * b + 3, 3 + 1.5 * amp * b, 0),
                 leg_l=(-1.5 * amp * max(0, w), 0, 0), leg_r=(-1.5 * amp * max(0, -w), 0, 0),
                 head=(1.5 * amp * _var(k + seed, 4.0), 2.5 * amp * _var(k + seed, 7.0), -1.2 * amp * w))
        if not arms:
            J.pop('arm_l'); J.pop('arm_r')
        self.pose(float(t), interp='BEZIER', **J)
        k += 1; t += 0.6
    return hz.T(t1)

def ease_reach(self, t, side, target, dur=0.45, antic=0.12, settle=6):
    """interaction with weight: a small anticipation away from the target, the reach (eased), an overshoot
    and a settle - instead of a rigid one-key aim. Returns the contact frame."""
    f = hz.T(t)
    self.pose(t - antic, interp='BEZIER', torso=(-3, 0, 0))
    self.reach(t + dur * 0.8, side, target)
    self.pose(t + dur * 0.8, interp='BEZIER', torso=(5, 0, 0))
    self.pose(t + dur * 0.8 + settle / 30.0, interp='BEZIER', torso=(3, 0, 0))
    return hz.T(t + dur * 0.8)

Avatar.idle = idle; Avatar.ease_reach = ease_reach


def frame_check(cam, avatars, frames, inset=0.06, top_ui=0.1, bottom_ui=0.24, min_h=0.04, verbose=True):
    """project every character's head box into the camera at each frame; flag heads cropped by the frame edge,
    under the HUD/caption bands, or too small to read. Returns a list of (frame, name, problem).
    (Re-implements the idea of snx mod_camqa for our rig; MIT credit in the skill notes.)"""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    bad = []
    for f in frames:
        sc.frame_set(f)
        for av in avatars:
            hb = av.arm.pose.bones['head']
            M = av.arm.matrix_world @ hb.matrix
            r, hh = av.hrad, av.hh
            pts = [M @ (hb.bone.matrix_local.inverted() @ Vector((x * r, y * r, av.hb + z * hh))) for x in (-1, 1) for y in (-1, 1) for z in (0, 1.15)]
            P = [world_to_camera_view(sc, cam, p) for p in pts]
            if all(p.z <= 0 for p in P):
                continue
            xs = [p.x for p in P]; ys = [p.y for p in P]
            vis = max(xs) > 0 and min(xs) < 1 and max(ys) > 0 and min(ys) < 1
            if not vis:
                continue
            msg = []
            if min(xs) < inset or max(xs) > 1 - inset: msg.append('crop-x %.2f..%.2f' % (min(xs), max(xs)))
            if max(ys) > 1 - top_ui: msg.append('under top HUD (y %.2f)' % max(ys))
            if min(ys) < bottom_ui and max(ys) < bottom_ui + 0.08: msg.append('in caption band (y %.2f)' % min(ys))
            if max(ys) - min(ys) < min_h: msg.append('tiny head (%.3f)' % (max(ys) - min(ys)))
            if msg:
                bad.append((f, av.name, '; '.join(msg)))
    if verbose:
        for b in bad:
            print('FRAME-QC', *b)
        print('FRAME-QC %s (%d issues)' % ('PASS' if not bad else 'CHECK', len(bad)))
    return bad
