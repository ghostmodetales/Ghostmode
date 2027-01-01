"""Original low-poly 'game accessory' hair for the classic R6 head (owner brief 2026-12-30: replace the moulded hair).

Built in rig space (studs) for a head centred on the z axis: cylinder radius 0.6, z 3.9-5.1, face toward +Y.
Every lock is a faceted prism strip (left edge, outer ridge, right edge, inner spine) - flat shaded, no subdivision -
so it reads as chunky angular game hair, not a smooth sculpt. Fringes always end above the brows (z >= 4.8 in front).
"""
import math, os, random
import bpy, bmesh
from mathutils import Vector

R = math.radians
D = bpy.data
CX, CZ, HR, ZTOP = 0.0, 4.5, 0.6, 5.1
# v6 (owner brief 2026-12-31: "replace angular, artificial hairstyles with detailed, layered" hair): the same lock layout,
# but every lock is a puffier rounded clump (subdivided, smooth shaded, satin material). GH_STYLE=facet restores the v5 prisms.
SMOOTH = os.environ.get('GH_STYLE', 'smooth') != 'facet'
PIECES = os.environ.get('GH_PIECES', '1') == '1'     # v9 top layer of separated pieces (0 = the v8 hair)
TK = 1.18 if SMOOTH else 1.0          # clump thickness factor
WK = 1.0         # clump width factor


STRANDS = {}


def strand_img(col):
    """our own 256x256 strand map, tinted by col: fine lengthwise strands (u), darker roots and lighter tips (v).
    Gives layered game hair a combed, matte texture instead of a moulded plastic blob (fix 2026-12-31)."""
    key = tuple(round(c, 3) for c in col)
    if key in STRANDS:
        return STRANDS[key]
    import random
    W = 256; rnd = random.Random(hash(key) & 0xffff)
    lines = [0.82 + 0.3 * rnd.random() for _ in range(W)]
    for i in range(W):
        if i % 9 in (0, 1):
            lines[i] *= 0.72                     # strand grooves
    px = []
    for j in range(W):
        v = j / (W - 1)
        g = 0.7 + 0.35 * min(1.0, v * 2.2)       # root shade -> lit mid
        g *= 1.0 + 0.18 * max(0.0, (v - 0.75) / 0.25)   # lighter tips
        for i in range(W):
            k = lines[i] * g
            px += [min(1.0, col[0] * k), min(1.0, col[1] * k), min(1.0, col[2] * k), 1.0]
    im = D.images.new('strands_%d' % len(STRANDS), W, W)
    im.pixels.foreach_set(px)
    import tempfile
    path = os.path.join(os.environ.get('GH_TEXDIR', tempfile.gettempdir()), 'gh_strands_%02x%02x%02x.png' % tuple(int(c * 255) for c in key))
    im.filepath_raw = path; im.file_format = 'PNG'; im.save()
    STRANDS[key] = im
    return im


def hmat(name, col, rough=0.62):
    m = D.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = tuple(col) + (1,)
    b.inputs['Roughness'].default_value = max(rough, 0.8)          # matte game hair, no plastic highlight
    b.inputs['Specular IOR Level'].default_value = 0.22
    if SMOOTH:
        tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = strand_img(col); tn.interpolation = 'Cubic'
        uvn = nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'strand'
        nt.links.new(uvn.outputs['UV'], tn.inputs['Vector'])
        nt.links.new(tn.outputs['Color'], b.inputs['Base Color'])
    return m


def _frame(p, t):
    """outward normal from the head axis (or up on the crown) and the strip's side axis"""
    out = Vector((p.x - CX, p.y, 0))
    if out.length < 0.25:
        out = Vector((p.x * 0.6, p.y * 0.6, 1.0))
    out.normalize()
    side = t.cross(out)
    if side.length < 1e-6:
        side = Vector((1, 0, 0))
    side.normalize()
    out = side.cross(t).normalized()
    return out, side


def lock(bm, pts, w0, w1, th, mi, twist=0.0):
    """faceted prism along pts: width w0 -> w1 (tip), ridge height th; closed, pointed tip"""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    rings = []
    for i, p in enumerate(pts):
        u = i / (n - 1)
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        out, side = _frame(p, t)
        if twist:
            ang = twist * u
            side = (side * math.cos(ang) + out * math.sin(ang)).normalized(); out = side.cross(t).normalized()
        w = (w0 + (w1 - w0) * u ** 1.4) * WK
        h = th * TK * (1 - 0.65 * u)
        if i == n - 1:
            tip = bm.verts.new(p + out * h * 0.3)
            rings.append([tip])
            break
        rings.append([bm.verts.new(p - side * w * 0.5), bm.verts.new(p + out * h), bm.verts.new(p + side * w * 0.5),
                      bm.verts.new(p - out * h * 0.25)])
    uvl = bm.loops.layers.uv.get('strand') or bm.loops.layers.uv.new('strand')
    nr = len(rings) - 1
    u0 = (hash((round(pts[0].x, 3), round(pts[0].y, 3))) % 97) / 97.0          # each lock samples its own strands
    def _uv(f, ks, i):
        for lp, (k, di) in zip(f.loops, ks):
            lp[uvl].uv = (u0 + 0.22 * (k / 4.0), (i + di) / nr)
    for i, (a, b) in enumerate(zip(rings[:-1], rings[1:])):
        if len(b) == 1:
            for k in range(4):
                f = bm.faces.new((a[k], a[(k + 1) % 4], b[0])); f.material_index = mi
                _uv(f, ((k, 0), (k + 1, 0), (k + 0.5, 1)), i)
        else:
            for k in range(4):
                f = bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k])); f.material_index = mi
                _uv(f, ((k, 0), (k + 1, 0), (k + 1, 1), (k, 1)), i)
    f = bm.faces.new(list(reversed(rings[0]))); f.material_index = mi


def on_head(th, z, rho=None, lift=0.0):
    """point on the head surface at azimuth th (0 = front, + toward the wearer's left/-X), height z, pushed out by lift"""
    if rho is None:
        if z <= ZTOP - 0.16:
            rho = HR
        else:                                    # rounded top edge (fillet radius 0.16) then flat crown
            k = min(1.0, (z - (ZTOP - 0.16)) / 0.16)
            rho = (HR - 0.16) + 0.16 * math.cos(math.asin(k))
    rho += lift
    return (-rho * math.sin(th), rho * math.cos(th), z)


def cap(bm, mi, hairline, lift=0.03, seg=18, rings=8):
    """faceted scalp cap that follows the head, cut at hairline(th) (z of the hairline per azimuth)"""
    grid = []
    for j in range(rings + 1):
        v = j / rings
        row = []
        for i in range(seg):
            th = 2 * math.pi * i / seg - math.pi
            z0 = hairline(th)
            if v < 0.55:                         # side band: hairline -> top edge
                z = z0 + (ZTOP - 0.08 - z0) * (v / 0.55)
                row.append(bm.verts.new(on_head(th, z, lift=lift)))
            else:                                # crown: edge -> centre
                k = (v - 0.55) / 0.45
                rho = (HR - 0.06) * (1 - k) + 0.001
                row.append(bm.verts.new((-(rho + lift) * math.sin(th), (rho + lift) * math.cos(th), ZTOP + lift * 0.9 + 0.03 * (1 - k))))
        grid.append(row)
    for j in range(rings):
        for i in range(seg):
            a, b = grid[j][i], grid[j][(i + 1) % seg]
            c, d = grid[j + 1][(i + 1) % seg], grid[j + 1][i]
            try:
                f = bm.faces.new((a, b, c, d)); f.material_index = mi
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)


def hanging(th, z_end, flare=0.05, lift=0.05, root_rho=0.32):
    """a lock from the crown, over the top edge, down the side to z_end (tip flares outward)"""
    return [on_head(th, ZTOP + 0.02, rho=root_rho, lift=lift * 0.5),
            on_head(th, ZTOP - 0.03, lift=lift),
            on_head(th, ZTOP - 0.2, lift=lift + 0.01),
            on_head(th, (ZTOP - 0.2 + z_end) / 2, lift=lift + flare * 0.4),
            on_head(th, z_end, lift=lift + flare * 1.35)]                # v8: tips curl outward a little more


def crown(th, reach=0.5, lift=0.1):
    """v8 crown layer: a short chunky lock radiating from the crown whorl over the top edge (catalog-hair layering cue)"""
    return [(0.0, -0.05, ZTOP + lift + 0.02), on_head(th, ZTOP + 0.02, rho=0.28, lift=lift),
            on_head(th + 0.12, ZTOP - 0.06, lift=lift + 0.02), on_head(th + 0.2, ZTOP - 0.06 - 0.3 * reach, lift=lift + 0.05)]


def fringe(th, sweep, z_end, lift=0.05):
    """a fringe lock: crown -> front edge -> swept sideways, tip ends at z_end (>= 4.8)"""
    return [on_head(th - sweep * 0.2, ZTOP + 0.02, rho=0.18, lift=lift * 0.5),
            on_head(th - sweep * 0.05, ZTOP - 0.02, lift=lift),
            on_head(th + sweep * 0.4, ZTOP - 0.13, lift=lift + 0.015),
            on_head(th + sweep, z_end, lift=lift + 0.03)]


def build(name, style, col, coll, seed=1, accent=None):
    """style: 'bob' (narrator), 'bun' (mom), 'ring' (Mr. Pell, bald crown). Returns the objects (rig space, unparented)."""
    rnd = random.Random(seed)
    base = tuple(col); lite = tuple(min(1, c * 1.28 + 0.01) for c in col); dark = tuple(c * 0.62 for c in col)
    mats = [hmat(name + '_hairA', base), hmat(name + '_hairB', lite), hmat(name + '_hairC', dark, 0.7)]
    bm = bmesh.new()
    objs = []
    if style == 'bob':
        cap(bm, 2, lambda th: 4.86 if abs(th) < R(50) else (4.4 if abs(th) < R(115) else 4.2))
        n = 20
        for i in range(n):                                       # outer layer: hanging locks around sides and back
            th = R(52) + (2 * math.pi - R(104)) * i / (n - 1)
            th = (th + math.pi) % (2 * math.pi) - math.pi
            back = abs(abs(th) - math.pi) < R(60)
            z_end = (4.02 if back else 4.1) + rnd.uniform(-0.04, 0.04)
            lock(bm, hanging(th, z_end, flare=0.07, lift=0.055), 0.3, 0.06, 0.09, i % 2)
        for i in range(14):                                      # second, shorter layer = visible layering / depth
            th = R(60) + (2 * math.pi - R(120)) * (i + 0.5) / 14
            th = (th + math.pi) % (2 * math.pi) - math.pi
            lock(bm, hanging(th, 4.42 + rnd.uniform(-0.05, 0.05), flare=0.05, lift=0.1, root_rho=0.24), 0.26, 0.05, 0.08, 1)
        for i, th in enumerate((R(-44), R(-26), R(-8), R(10), R(28), R(46))):    # side-swept fringe toward the wearer's left
            lock(bm, fringe(th, R(22), 4.84 + 0.03 * (i % 2) + (0.06 if abs(th) < R(20) else 0.0), lift=0.06), 0.27, 0.05, 0.085, i % 2)
        for sx in (-1, 1):                                       # temple locks frame the face but stay outside the eyes
            lock(bm, hanging(sx * R(58), 4.18, flare=0.03, lift=0.06, root_rho=0.3), 0.22, 0.05, 0.08, 0)
    elif style == 'bun':
        cap(bm, 2, lambda th: 4.95 if abs(th) < R(44) else (4.45 if abs(th) < R(120) else 4.35))
        for i in range(16):                                      # slicked-back locks: hairline -> crown -> bun
            th = -math.pi + 2 * math.pi * i / 16
            if abs(th) < R(65):
                p = [on_head(th, 4.95, lift=0.04), on_head(th * 0.9, ZTOP - 0.04, lift=0.06), on_head(th * 0.5, ZTOP + 0.06, rho=0.25, lift=0.04),
                     (0.0, -0.32, ZTOP + 0.05)]
            else:
                z0 = 4.5 if abs(th) < R(120) else 4.38
                p = [on_head(th, z0, lift=0.04), on_head(th, (z0 + ZTOP) / 2, lift=0.06), on_head(th, ZTOP - 0.04, lift=0.06), (0.0, -0.42, ZTOP - 0.02)]
            lock(bm, p, 0.34, 0.16, 0.045, i % 2)
        for sx in (-1, 1):                                       # side curtains frame the face (outside the eyes), to the jaw
            for k, (th, z1, w) in enumerate(((R(40), 4.14, 0.24), (R(54), 4.06, 0.3), (R(72), 4.1, 0.3))):
                lock(bm, [on_head(sx * (th - R(8)), ZTOP - 0.02, rho=0.36, lift=0.03), on_head(sx * th, ZTOP - 0.1, lift=0.07),
                          on_head(sx * (th + R(3)), 4.6, lift=0.1), on_head(sx * (th + R(5)), z1, lift=0.13)], w, 0.08, 0.08, (k + 1) % 2)
        bun = bmesh.new()
        bmesh.ops.create_icosphere(bun, subdivisions=1, radius=0.3)
        for v in bun.verts:
            v.co = Vector((v.co.x * 1.05, v.co.y * 0.85 - 0.62, v.co.z * 0.92 + ZTOP - 0.02))
        me = D.meshes.new(name + '_bun'); bun.to_mesh(me); bun.free()
        me.materials.append(mats[0])
        ob = D.objects.new(name + '_bun', me); coll.objects.link(ob); objs.append(ob)
        for k in range(5):                                       # wrapped strands on the bun
            a = k * 2 * math.pi / 5
            lock(bm, [(0.3 * math.cos(a), -0.62 + 0.2 * math.sin(a), ZTOP + 0.24), (0.33 * math.cos(a + 0.8), -0.62 - 0.26 * math.sin(a + 0.8), ZTOP),
                      (0.26 * math.cos(a + 1.6), -0.62 + 0.18 * math.sin(a + 1.6), ZTOP - 0.24)], 0.16, 0.06, 0.05, 1)
        tie = bmesh.new()
        bmesh.ops.create_cone(tie, cap_ends=True, segments=10, radius1=0.2, radius2=0.2, depth=0.07)
        for v in tie.verts:
            v.co = Vector((v.co.x, v.co.z - 0.4, v.co.y + ZTOP - 0.02))
        me = D.meshes.new(name + '_tie'); tie.to_mesh(me); tie.free(); me.materials.append(hmat(name + '_tiem', accent or (0.55, 0.1, 0.12), 0.5))
        ob = D.objects.new(name + '_tie', me); coll.objects.link(ob); objs.append(ob)
    elif style == 'short':                                       # v6: boys/men - full short cut with a forward quiff
        cap(bm, 2, lambda th: 4.92 if abs(th) < R(50) else (4.62 if abs(th) < R(115) else 4.48))
        for i in range(22):
            th = R(48) + (2 * math.pi - R(96)) * i / 21
            th = (th + math.pi) % (2 * math.pi) - math.pi
            z1 = (4.5 if abs(th) > R(115) else 4.6) + rnd.uniform(-0.03, 0.03)
            lock(bm, hanging(th, z1, flare=0.04, lift=0.045, root_rho=0.3), 0.3, 0.1, 0.075, i % 2)
        for i, th in enumerate((R(-40), R(-22), R(-6), R(10), R(26), R(42))):
            lock(bm, fringe(th, R(14), 4.98 + 0.03 * (i % 2), lift=0.07), 0.3, 0.08, 0.09, (i + 1) % 2)
    elif style == 'ring':
        for i in range(22):                                      # short grey locks around the sides/back, bald crown
            th = R(62) + (2 * math.pi - R(124)) * i / 21
            th = (th + math.pi) % (2 * math.pi) - math.pi
            z0 = 4.86 + rnd.uniform(-0.03, 0.03); z1 = 4.36 + rnd.uniform(-0.04, 0.04)
            lock(bm, [on_head(th, z0, lift=0.03), on_head(th + R(4), (z0 + z1) / 2, lift=0.07), on_head(th + R(6), z1, lift=0.05)], 0.3, 0.12, 0.07, i % 2)
        for sx in (-1, 1):                                       # tufts over the ears
            lock(bm, [on_head(sx * R(80), 4.78, lift=0.05), on_head(sx * R(78), 4.6, lift=0.11), on_head(sx * R(74), 4.44, lift=0.08)], 0.3, 0.1, 0.08, 0)
    if style in ('bob', 'short'):                                # v8: crown layer on top (fills the flat cap, adds volume)
        for i in range(10):
            th = -math.pi + 2 * math.pi * (i + 0.3) / 10
            if abs(th) < R(40):
                continue                                         # keep the fringe clean
            lock(bm, crown(th, reach=0.55 if style == 'bob' else 0.35, lift=0.1 + 0.02 * (i % 2)), 0.32 * WK, 0.1, 0.075, (i + 1) % 2)
    if style in ('bob', 'short') and PIECES:
        # v9 (owner brief 2027-01-01 "replace helmet-like hair"): a helmet reads from an EVEN hem and a closed surface.
        # Catalog-style hair breaks both: a top layer of thinner twisted "pieces" with uneven lengths (+-0.14 studs),
        # lifted off the layer below (dark gaps = depth), tips flicking outward, plus a few wisps at the nape.
        k_ = 26 if style == 'bob' else 18
        for i in range(k_):
            th = R(50) + (2 * math.pi - R(100)) * (i + rnd.uniform(0.1, 0.9)) / k_
            th = (th + math.pi) % (2 * math.pi) - math.pi
            back = abs(abs(th) - math.pi) < R(60)
            if style == 'bob':
                z_end = (3.98 if back else 4.08) + rnd.uniform(-0.14, 0.1)
            else:
                z_end = (4.46 if back else 4.56) + rnd.uniform(-0.08, 0.06)
            lock(bm, hanging(th, z_end, flare=0.11 + rnd.uniform(0, 0.06), lift=0.085 + 0.025 * (i % 3), root_rho=0.2 + 0.08 * rnd.random()),
                 0.17 + 0.05 * rnd.random(), 0.02, 0.06, i % 3 == 0, twist=rnd.uniform(-0.5, 0.5))
        for i in range(5 if style == 'bob' else 3):              # nape wisps: short, thin, pointing down and out
            th = math.pi + R(-36 + 18 * i)
            th = (th + math.pi) % (2 * math.pi) - math.pi
            z0 = (4.2 if style == 'bob' else 4.55)
            lock(bm, [on_head(th, z0 + 0.12, lift=0.06), on_head(th + R(3), z0 - 0.04, lift=0.1), on_head(th + R(6), z0 - 0.18 - 0.05 * (i % 2), lift=0.16)],
                 0.12, 0.02, 0.045, 0)
        for i, th in enumerate((R(-34), R(-14), R(6), R(24))):  # two-tone fringe pieces over the fringe (separated strands)
            z_ = (4.82 if style == 'bob' else 4.96) + 0.05 * (i % 2)
            lock(bm, fringe(th + R(4), R(26), z_, lift=0.1), 0.15, 0.02, 0.06, 1 if i % 2 else 0, twist=0.3 * (1 if i % 2 else -1))
    me = D.meshes.new(name + '_hair'); bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = SMOOTH
    ob = D.objects.new(name + '_hair', me); coll.objects.link(ob); objs.append(ob)
    if SMOOTH:
        for o_ in objs:
            if o_.type == 'MESH':
                for p in o_.data.polygons:
                    p.use_smooth = True
                m_ = o_.modifiers.new('clump', 'SUBSURF'); m_.levels = 2; m_.render_levels = 2
    if style == 'bob' and accent:                                # the narrator's red hair clip (protagonist identity)
        cm = bmesh.new(); bmesh.ops.create_cube(cm, size=1.0)
        for v in cm.verts:
            v.co = Vector((v.co.x * 0.26, v.co.y * 0.07, v.co.z * 0.09))
        bmesh.ops.rotate(cm, verts=cm.verts, cent=(0, 0, 0), matrix=__import__('mathutils').Matrix.Rotation(R(-30), 3, 'Y'))
        bmesh.ops.rotate(cm, verts=cm.verts, cent=(0, 0, 0), matrix=__import__('mathutils').Matrix.Rotation(R(-38), 3, 'Z'))
        p = Vector(on_head(R(-46), 4.98, lift=0.14))
        for v in cm.verts:
            v.co += p
        me = D.meshes.new(name + '_clip'); cm.to_mesh(me); cm.free(); me.materials.append(hmat(name + '_clipm', accent, 0.45))
        ob = D.objects.new(name + '_clip', me); coll.objects.link(ob); objs.append(ob)
    return objs
