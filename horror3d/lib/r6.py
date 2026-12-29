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
        'suspicious', 'blink', 'talk_a', 'talk_o', 'look_l', 'look_r', 'terrified', 'relief']
_LAYOUT = None

def layout():
    global _LAYOUT
    if _LAYOUT is None:
        _LAYOUT = json.load(open(os.path.join(ASSETS, 'layout.json')))
    return _LAYOUT

# ------------------------------------------------------------------ materials
def cloth_mat(name, img, rough=0.78, bump=0.18, sheen=0.25):
    m = D.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = sheen
    tx = n.new('ShaderNodeTexImage'); tx.image = D.images.load(img, check_existing=True); tx.interpolation = 'Cubic'
    l.new(tx.outputs['Color'], b.inputs['Base Color'])
    if bump:
        nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900.0; nz.inputs['Detail'].default_value = 4.0
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.002
        l.new(nz.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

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
    mp.inputs['Scale'].default_value = (0.25, 0.25, 1)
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

def hair_mat(name, col):
    m = D.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = tuple(col) + (1,)
    b.inputs['Roughness'].default_value = 0.42
    b.inputs['Coat Weight'].default_value = 0.2
    b.inputs['Sheen Weight'].default_value = 0.3
    tc = n.new('ShaderNodeTexCoord')
    wv = n.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'
    wv.inputs['Scale'].default_value = 9.0; wv.inputs['Distortion'].default_value = 2.0; wv.inputs['Detail'].default_value = 2.0
    l.new(tc.outputs['Object'], wv.inputs['Vector'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.07; bp.inputs['Distance'].default_value = 0.002
    l.new(wv.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    cr = n.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = tuple(c * 0.85 for c in col) + (1,)
    cr.color_ramp.elements[1].color = tuple(min(1, c * 1.12) for c in col) + (1,)
    l.new(wv.outputs['Fac'], cr.inputs['Fac']); l.new(cr.outputs['Color'], b.inputs['Base Color'])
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

# ------------------------------------------------------------------ designs
DESIGNS = {
    'kid':   dict(skin=(0.86, 0.56, 0.36), hair=(0.13, 0.055, 0.025), style='bob', clip=(0.8, 0.06, 0.08), iris_face='kid', scale=0.92),
    'mom':   dict(skin=(0.8, 0.5, 0.32), hair=(0.2, 0.06, 0.018), style='bun', iris_face='mom', scale=1.04),
    'dad':   dict(skin=(0.6, 0.36, 0.2), hair=(0.035, 0.022, 0.014), style='short', iris_face='dad', scale=1.08),
    'pell':  dict(skin=(0.82, 0.56, 0.42), hair=(0.62, 0.62, 0.64), style='ring', iris_face='pell', scale=1.02),
    'guest': dict(skin=(0.5, 0.51, 0.53), hair=(0.02, 0.02, 0.025), style='hat', iris_face=None, scale=1.38),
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
    def __init__(self, name, design='kid', loc=(0, 0, 0), rot_z=0.0, variant='R6', scale=1.0, face_style=None, holds=None):
        self.name, self.variant = name, variant
        d = DESIGNS[design]
        S = STUD * scale * d.get('scale', 1.0); self.S = S
        bev = {'R6': 0.035, 'R6C': 0.09, 'R15': 0.14}[variant]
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
        tex = lambda p: os.path.join(ASSETS, '%s_%s.png' % (design, p))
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
                add(box_part(f'{name}_arm_{sd}', 'arm', xa + e, xb - e, -0.5 * S, 0.5 * S, 2 * S, 4 * S, ma, bev * S), 'arm_' + sd)
                add(box_part(f'{name}_leg_{sd}', 'leg', lx0 + e, lx1 - e, -0.5 * S, 0.5 * S, 0, 2 * S, ml, bev * S), 'leg_' + sd)
        hrad, hh = 0.62 * S, 1.22 * S
        hd = head_mesh(name + '_head', hrad, hh, 0.22 * S if variant != 'R6' else 0.16 * S, self.mhead)
        hd.location = (0, 0, 3.98 * S)
        add(hd, 'head')
        self.hb = 3.98 * S; self.hrad, self.hh = hrad, hh
        self._hair(d, variant)
        if holds:
            holds.parent = arm; holds.parent_type = 'BONE'; holds.parent_bone = 'torso'
        self._face_cell = self.mhead.node_tree.nodes.get('cell')
        if self._face_cell:
            self.face(1, 'neutral')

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
        elif d['style'] == 'bob':   # sculpted bob: one shell with lock ridges, scalloped ends, side-swept fringe
            objs.append(bob_shell(self.name + '_hair', hb, r, hh, S, hm))
            objs.append(hz.cube(self.name + '_clip', (r * 0.8, -r * 0.66, hb + hh * 0.86), (0.32 * S, 0.1 * S, 0.11 * S),
                                hz.mat(self.name + '_clipm', d['clip'], 0.3, coat=0.6), bevel=0.02 * S, rot=(0, R(-22), R(40))))
        elif d['style'] == 'bun':   # pulled back, side-swept fringe, bun at the crown
            objs.append(bob_shell(self.name + '_hair', hb, r, hh, S, hm, length=0.42, flare_k=0.02, ridge_k=0.04, brow_f=0.9, sweep_k=0.06))
            objs.append(blob(self.name + '_bun', (0, r * 0.72, hb + hh * 1.0), (0.36 * S, 0.34 * S, 0.32 * S), (R(-20), 0, 0), hm, seg=24))
            objs.append(hz.cyl(self.name + '_tie', (0, r * 0.55, hb + hh * 0.95), 0.2 * S, 0.06 * S,
                               hz.mat(self.name + '_tiem', (0.5, 0.08, 0.1), 0.4), rot=(R(70), 0, 0)))
        elif d['style'] == 'short':
            objs.append(bob_shell(self.name + '_hair', hb, r, hh, S, hm, length=0.58, flare_k=0.0, ridge_k=0.05, brow_f=0.93, sweep_k=0.03))
        elif d['style'] == 'ring':  # bald on top, grey ring over the ears and the back
            objs.append(bob_shell(self.name + '_hair', hb, r, hh, S, hm, length=0.4, flare_k=0.03, ridge_k=0.06, brow_f=0.93, cut_top=0.74, keep_front=False))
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
            for fc in self.arm.animation_data.action.fcurves if hasattr(self.arm.animation_data.action, 'fcurves') else []:
                pass
        return f

    def face(self, t, expr):
        if not self._face_cell:
            return
        f = hz.T(t) if isinstance(t, float) else t
        i = EXPR.index(expr)
        self._face_cell.inputs['Location'].default_value = ((i % 4) * 0.25, (3 - i // 4) * 0.25, 0)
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

    def place(self, t, loc=None, rot_z=None, interp='BEZIER'):
        f = hz.T(t) if isinstance(t, float) else t
        if loc is not None:
            self.arm.location = loc; self.arm.keyframe_insert('location', frame=f)
        if rot_z is not None:
            self.arm.rotation_euler = (0, 0, rot_z); self.arm.keyframe_insert('rotation_euler', frame=f)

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
