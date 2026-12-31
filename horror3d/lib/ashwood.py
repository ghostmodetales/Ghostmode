"""ASHWOOD set kit: reusable procedural sets for the In-this-town series (bpy 5.0.1, Cycles).
Every set builds at the origin inside its own collection, then is moved to an offset so several sets can live
in one scene file; shots switch sets by keying collection visibility (show_set)."""
import bpy, math, random, os
import hz
from mathutils import Vector

R = math.radians
D = bpy.data
SETS = {}


class Set:
    """with Set('porch', (0, 0, 0)): ...build in LOCAL coordinates...
    Everything created inside goes into collection set_<name> and is parented to an empty at <offset>, so local
    coordinates (incl. animation keys) stay valid. Several sets can share an offset (environment + a cast)."""
    def __init__(self, name, offset=(0, 0, 0)):
        self.name, self.offset = name, Vector(offset)

    def __enter__(self):
        self.before = set(D.objects)
        self.coll = D.collections.new('set_' + self.name)
        bpy.context.scene.collection.children.link(self.coll)
        SETS[self.name] = self
        return self

    def __exit__(self, *a):
        self.root = D.objects.new('setroot_' + self.name, None)
        self.coll.objects.link(self.root)
        self.root.location = self.offset
        for o in set(D.objects) - self.before:
            if o is self.root:
                continue
            for c in list(o.users_collection):
                c.objects.unlink(o)
            self.coll.objects.link(o)
            if o.parent is None:
                o.parent = self.root
        return False

    def at(self, *p):
        """local set coordinate -> world"""
        return tuple(Vector(p) + self.offset)


_MANUAL = None


def show(frame, names):
    """from <frame> on, render only the casts (sets named c_*) in <names>. Environments stay visible (they are
    2 km apart). Objects that already have their own hide_render keys (props that appear/disappear) are left alone."""
    global _MANUAL
    if _MANUAL is None:
        _MANUAL = set()
        for o in D.objects:
            ad = o.animation_data
            if ad and ad.action and any(fc.data_path == 'hide_render' for fc in hz._fcurves(ad.action)):
                _MANUAL.add(o.name)
    for k, s in SETS.items():
        if not k.startswith('c_'):
            continue
        hid = k not in names
        for o in s.coll.objects:
            if o.name in _MANUAL:
                continue
            o.hide_render = hid
            o.keyframe_insert('hide_render', frame=frame)


def finish_show():
    for o in D.objects:
        ad = o.animation_data
        if ad and ad.action:
            for fc in hz._fcurves(ad.action):
                if fc.data_path in ('hide_render', 'hide_viewport'):
                    for k in fc.keyframe_points:
                        k.interpolation = 'CONSTANT'


def adopt(objs_root, set_name):
    """move an object hierarchy (e.g. a Folk) into a set collection (world placement unchanged)"""
    c = SETS[set_name].coll
    stack = [objs_root]
    while stack:
        o = stack.pop()
        for cc in list(o.users_collection):
            cc.objects.unlink(o)
        c.objects.link(o)
        stack.extend(o.children)


# ------------------------------------------------------------------ materials
def siding(name, color):
    m = hz.mat(name, color, 0.75)
    n, l = m.node_tree.nodes, m.node_tree.links
    tc = n.new('ShaderNodeTexCoord')
    wv = n.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'; wv.wave_profile = 'SAW'
    wv.inputs['Scale'].default_value = 4.2
    l.new(tc.outputs['Object'], wv.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3; nz.inputs['Detail'].default_value = 8
    l.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = hz._ramp(m, nz.outputs['Fac'], [(0.35, tuple(x * 0.7 for x in color)), (0.7, color)])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 0.3
    l.new(cr, mx.inputs['A']); l.new(wv.outputs['Color'], mx.inputs['B'])
    l.new(mx.outputs['Result'], hz._bsdf(m).inputs['Base Color'])
    hz._bump(m, wv.outputs['Fac'], 0.6, 0.01)
    return m


def shingles(name, color):
    m = hz.mat(name, color, 0.85)
    n, l = m.node_tree.nodes, m.node_tree.links
    tc = n.new('ShaderNodeTexCoord')
    br = n.new('ShaderNodeTexBrick')
    br.inputs['Scale'].default_value = 3.0; br.inputs['Row Height'].default_value = 0.3; br.inputs['Brick Width'].default_value = 0.6
    br.inputs['Color1'].default_value = tuple(color) + (1,)
    br.inputs['Color2'].default_value = tuple(x * 0.7 for x in color) + (1,)
    br.inputs['Mortar'].default_value = (0.01, 0.01, 0.01, 1); br.inputs['Mortar Size'].default_value = 0.01
    l.new(tc.outputs['Object'], br.inputs['Vector'])
    l.new(br.outputs['Color'], hz._bsdf(m).inputs['Base Color'])
    hz._bump(m, br.outputs['Fac'], 0.5, 0.02)
    return m


def text(name, body, loc, size, m, rot=(R(90), 0, 0), align='CENTER', font=None, extrude=0.004):
    cu = D.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = 'CENTER'
    cu.extrude = extrude
    if font:
        cu.font = D.fonts.load(font, check_existing=True)
    o = D.objects.new(name, cu)
    hz.link(o)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(m)
    return o


FONT_DIR = '/usr/share/fonts'
def font(name):
    for root, _, fs in os.walk(FONT_DIR):
        for f in fs:
            if f == name:
                return os.path.join(root, f)
    base = os.path.dirname(os.path.abspath(__file__))
    for here in (os.path.join(base, '..', 'itt', 'assets', name), os.path.join(base, '..', '..', 'studio', 'fonts', name)):
        if os.path.exists(here):
            return here
    return None


# ------------------------------------------------------------------ house + yard (local coords: house front y=7)
def house(tag='h', wall_c=(0.28, 0.42, 0.4), roof_c=(0.16, 0.07, 0.06), door_c=(0.5, 0.06, 0.04), night=False, lit=('DL', 'DR'), porch_lamp=False):
    wall = siding(tag + 'siding', wall_c)
    trim = hz.mat(tag + 'trim', (0.86, 0.85, 0.8), 0.55)
    hb = hz.cube(tag + 'house', (0, 10, 3.0), (10, 6, 6.0), wall)
    wins = {'L': (-2.8, 4.4), 'R': (2.8, 4.4), 'DL': (-2.8, 1.6), 'DR': (2.8, 1.6)}
    for k_, (x_, z_) in wins.items():
        cut = hz.cube(tag + 'cut' + k_, (x_, 7.4, z_), (1.3, 1.0, 1.55))
        bo = hb.modifiers.new('b' + k_, 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut; bo.solver = 'EXACT'
        cut.hide_render = True; cut.hide_viewport = True
    rm = shingles(tag + 'shing', roof_c)
    for sgn in (-1, 1):
        hz.cube(tag + 'roof%d' % sgn, (0, 10 + sgn * 1.6, 7.0), (10.8, 3.9, 0.22), rm, rot=(sgn * R(38), 0, 0))
    hz.cube(tag + 'gable', (0, 7.02, 6.9), (6.0, 0.1, 2.0), wall)
    hz.cube(tag + 'chimney', (3.0, 10.5, 8.0), (0.8, 0.8, 2.8), hz.mat_plaster(tag + 'brick', (0.3, 0.12, 0.08), 0.9, 0.5, 6))
    glass = hz.mat_glass(tag + 'wglass', (0.85, 0.88, 0.9), 0.04)
    glow = hz.mat_emit(tag + 'wglow', (1.0, 0.62, 0.3), 3.2)
    dark = hz.mat(tag + 'wdark', (0.03, 0.035, 0.04), 0.6)
    curtain = hz.mat(tag + 'curtain', (0.8, 0.7, 0.5), 0.9, emit=(1.0, 0.6, 0.3), emit_str=0.9 if night else 0.0)
    for k, (x, z) in wins.items():
        for bx, bz, bw, bh in ((x, z + 0.82, 1.5, 0.12), (x, z - 0.82, 1.6, 0.14), (x - 0.7, z, 0.12, 1.75), (x + 0.7, z, 0.12, 1.75)):
            hz.cube(tag + 'wtrim%s%g%g' % (k, bx, bz), (bx, 6.94, bz), (bw, 0.1, bh), trim)
        on = night and k in lit
        hz.cube(tag + 'wpane' + k, (x, 6.93, z), (1.25, 0.04, 1.5), glass)
        hz.cube(tag + 'wback' + k, (x, 7.86, z), (1.3, 0.05, 1.55), glow if on else dark)
        for sx in (-1, 1):
            hz.cube(tag + 'cur%s%d' % (k, sx), (x + sx * 0.52, 7.02, z), (0.24, 0.03, 1.45), curtain)
        hz.cube(tag + 'mull' + k, (x, 6.9, z), (0.05, 0.03, 1.5), trim)
        hz.cube(tag + 'mullh' + k, (x, 6.9, z), (1.25, 0.03, 0.05), trim)
        # shutters
        for sx in (-1, 1):
            hz.cube(tag + 'shut%s%d' % (k, sx), (x + sx * 0.98, 6.92, z), (0.38, 0.06, 1.6), hz.mat(tag + 'shutm', tuple(c * 0.55 for c in wall_c), 0.6))
        if on:
            hz.light('AREA', tag + 'wl' + k, (x, 7.7, z), 25, (1, 0.6, 0.3), 1.2, rot=(R(90), 0, 0))
    hz.cube(tag + 'deck', (0, 6.0, 0.35), (5.0, 2.2, 0.3), hz.mat_wood(tag + 'deckW', (0.3, 0.2, 0.13), (0.12, 0.08, 0.05), plank=2.5))
    for i in range(3):
        hz.cube(tag + 'step%d' % i, (0, 4.75 - i * 0.28, 0.25 - i * 0.1), (1.6, 0.3, 0.12), trim)
    for px in (-2.3, -0.9, 0.9, 2.3):
        hz.cube(tag + 'post%g' % px, (px, 5.05, 1.6), (0.14, 0.14, 2.6), trim)
    hz.cube(tag + 'proof', (0, 5.9, 3.0), (5.4, 2.5, 0.16), rm, rot=(R(-8), 0, 0))
    for rx in (-1.6, 1.6):
        hz.cube(tag + 'rail%g' % rx, (rx, 5.0, 0.95), (1.4, 0.06, 0.06), trim)
        for bi in range(7):
            hz.cube(tag + 'bal%g_%d' % (rx, bi), (rx - 0.6 + bi * 0.2, 5.0, 0.72), (0.04, 0.04, 0.45), trim)
    d = hz.cube(tag + 'door', (0, 6.95, 1.55), (1.0, 0.08, 2.1), hz.mat(tag + 'doorm', door_c, 0.45, coat=0.4))
    hz.sphere(tag + 'knob', (0.35, 6.9, 1.45), 0.04, hz.mat(tag + 'brass', (0.8, 0.6, 0.25), 0.25, metal=1.0), seg=12)
    hz.cube(tag + 'dtrim', (0, 6.97, 1.6), (1.25, 0.06, 2.3), trim)
    hz.cube(tag + 'mailbox', (2.2, 1.0, 1.0), (0.25, 0.45, 0.25), hz.mat(tag + 'mb', (0.1, 0.12, 0.3), 0.4, metal=0.5), bevel=0.05)
    hz.cyl(tag + 'mbpost', (2.2, 1.0, 0.45), 0.04, 0.9, hz.mat(tag + 'mbp', (0.3, 0.2, 0.12), 0.8), 8)
    lamp = hz.sphere(tag + 'porchbulb', (0.85, 6.85, 2.55), 0.07, hz.mat_emit(tag + 'pb', (1, 0.75, 0.4), 30 if porch_lamp else 0.5))
    if porch_lamp:
        hz.light('POINT', tag + 'porchlamp', (0.85, 6.6, 2.5), 40, (1, 0.7, 0.35), 0.05)
    return hb


def _cone(name, loc, r1, r2, h, m, verts=8):
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts, radius1=r1, radius2=r2, depth=h)
    me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    o = D.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc
    if m:
        me.materials.append(m)
    return o


def game_tree(tag, loc, h=5.0, kind='round', seed=0, leaf=(0.2, 0.55, 0.12)):
    """v8 (owner brief 2027-01-01: "replace simplistic trees"): a faceted low-poly game tree, like a catalog model.
    round = tapered trunk, two branch stubs, three tiers of faceted canopy clumps in three leaf shades;
    pine  = trunk + four stacked faceted cones. Materials are named gtbark / gtleaf<i>_<hex> so rbxmat gives them CC0 detail."""
    rng = random.Random(seed)
    x, y, z = loc
    bark = D.materials.get('gtbark') or hz.mat('gtbark', (0.36, 0.24, 0.14), 0.85)
    shades = [tuple(min(1, c * k) for c in leaf) for k in (0.8, 1.0, 1.22)]
    lm = []
    for i, c in enumerate(shades):
        nm = 'gtleaf%d_%02x%02x%02x' % ((i,) + tuple(int(v * 255) for v in c))
        lm.append(D.materials.get(nm) or hz.mat(nm, c, 0.8))
    tw = 0.07 * h ** 0.8
    _cone(tag + 'trunk', (x, y, z + h * 0.3), tw, tw * 0.6, h * 0.6, bark, 7)
    if kind == 'pine':
        for k in range(4):
            r = h * (0.36 - 0.075 * k); zz = z + h * (0.35 + 0.17 * k)
            _cone(tag + 'cone%d' % k, (x, y, zz + h * 0.1), r, r * 0.25 if k < 3 else 0.0, h * 0.3, lm[k % 3], 8)
        return
    for k in range(2):                                   # branch stubs
        a = rng.random() * 6.28
        b = _cone(tag + 'br%d' % k, (x + math.cos(a) * h * 0.08, y + math.sin(a) * h * 0.08, z + h * (0.5 + 0.08 * k)), tw * 0.45, tw * 0.25, h * 0.22, bark, 6)
        b.rotation_euler = (math.radians(50) * math.sin(a), -math.radians(50) * math.cos(a), 0)
    n = 0
    for tier, (zf, rad, cnt, spread) in enumerate(((0.62, 0.30, 4, 0.30), (0.78, 0.27, 3, 0.22), (0.92, 0.22, 1, 0.0))):
        for j in range(cnt):
            a = 6.28 * j / max(1, cnt) + rng.random() * 0.6
            r = h * rad * (0.85 + 0.3 * rng.random())
            o = hz.icosphere(tag + 'can%d' % n, (x + math.cos(a) * h * spread, y + math.sin(a) * h * spread, z + h * zf), r, lm[(tier + j) % 3], sub=1)
            o.scale = (1, 1, 0.82)
            for p_ in o.data.polygons:
                p_.use_smooth = False
            n += 1


def yard(tag='y', season='autumn', seed=4, fence_on=True):
    m = hz.mat_plaster(tag + 'lawn', (0.09, 0.15, 0.04), 0.95, 0.35, 18)
    hz.plane(tag + 'lawn', (0, 0, 0), (120, 120), m)
    hz.cube(tag + 'walk', (0, 2.4, 0.01), (1.3, 4.4, 0.02), hz.mat_plaster(tag + 'walkM', (0.45, 0.44, 0.42), 0.9, 0.5, 8))
    hz.cube(tag + 'street', (0, -4.5, 0.005), (80, 6, 0.01), hz.mat_plaster(tag + 'asph', (0.05, 0.05, 0.055), 0.8, 0.3, 12))
    hz.cube(tag + 'curb', (0, -1.45, 0.06), (80, 0.25, 0.12), hz.mat_plaster(tag + 'curbm', (0.5, 0.5, 0.48), 0.8, 0.3, 8))
    rng = random.Random(seed)
    leaf = {'summer': (0.05, 0.12, 0.03), 'autumn': (0.55, 0.14, 0.02), 'spring': (0.1, 0.2, 0.05)}[season]
    leaf2 = (0.75, 0.32, 0.02)
    bark = hz.mat(tag + 'bark', (0.07, 0.05, 0.04), 0.9)
    lms = [hz.mat_plaster(tag + 'leafA', leaf, 0.85, 0.6, 9), hz.mat_plaster(tag + 'leafB', leaf2, 0.85, 0.6, 9)]
    spots = ((-8.5, 9), (8.6, 8), (-12, 14), (12.5, 13), (-6.5, 16), (7, 17), (-16, 6), (16, 5), (-11, 3), (11.5, 2.5))
    gl = {'summer': (0.2, 0.55, 0.12), 'autumn': (0.85, 0.42, 0.1), 'spring': (0.3, 0.65, 0.18)}[season]
    for i, (x, y) in enumerate(spots):                # v8 game trees (every 3rd a pine); leafA/B kept for lookdev colour hooks
        h = 6 + rng.random() * 3
        game_tree(tag + 'gt%d' % i, (x, y, 0), h=h, kind='pine' if i % 3 == 2 else 'round', seed=seed * 10 + i,
                  leaf=gl if i % 3 != 2 else (0.14, 0.42, 0.16))
    # fallen leaves on the lawn
    lf = hz.mat(tag + 'leafG', (0.6, 0.2, 0.02), 0.8)
    for i in range(140):
        x, y = (rng.random() - 0.5) * 16, rng.random() * 6.5 - 1.2
        if abs(x) < 0.8 and y > 0.2:
            continue
        hz.cube(tag + 'lf%d' % i, (x, y, 0.012), (0.12, 0.08, 0.008), lf, rot=(0, 0, rng.random() * 6.3))
    if fence_on:
        pm = hz.mat(tag + 'picket', (0.86, 0.86, 0.82), 0.6)
        for i in range(-22, 23):
            if abs(i) < 2:
                continue
            p = hz.cube(tag + 'pk%d' % i, (i * 0.36, -0.6, 0.5), (0.1, 0.04, 1.0), pm)
        hz.cube(tag + 'fr1', (0, -0.62, 0.75), (16, 0.04, 0.07), pm)
        hz.cube(tag + 'fr2', (0, -0.62, 0.3), (16, 0.04, 0.07), pm)
        for sx in (-1, 1):      # side fences along the lot lines
            for i in range(21):
                hz.cube(tag + 'spk%d_%d' % (sx, i), (sx * 4.7, -0.6 + i * 0.36, 0.5), (0.04, 0.1, 1.0), pm)
            hz.cube(tag + 'sfr%d' % sx, (sx * 4.72, 3.0, 0.75), (0.04, 7.3, 0.07), pm)
        # two trees behind the house corners (the Guest's first spot)
        for i, (x, y) in enumerate(((-6.4, 10.8), (6.6, 11.4))):
            game_tree(tag + 'btr%d' % i, (x, y, 0), h=7.5, kind='round', seed=90 + i, leaf=gl)

def streetlight(tag, x=-5.5, y=-1.6, on=True, energy=900):
    pole = hz.mat(tag + 'pole', (0.08, 0.09, 0.1), 0.4, metal=0.8)
    hz.cyl(tag + 'slpole', (x, y, 2.6), 0.07, 5.2, pole, 12)
    hz.cube(tag + 'slarm', (x + 0.6, y, 5.15), (1.3, 0.08, 0.08), pole)
    hz.sphere(tag + 'slbulb', (x + 1.15, y, 5.0), 0.14, hz.mat_emit(tag + 'slb', (1, 0.72, 0.4), 40 if on else 0), scale=(1.4, 1, 0.6))
    if on:
        hz.light('SPOT', tag + 'sl', (x + 1.15, y, 4.95), energy, (1, 0.62, 0.32), rot=(0, 0, 0), spot=95, blend=0.6, shadow_soft=0.1)


def radio_tower(tag, loc, h=40):
    """WASH-9: lattice tower on the hill with a blinking red light (recurring landmark)"""
    st = hz.mat(tag + 'steel', (0.25, 0.22, 0.2), 0.5, metal=0.7)
    x, y, z = loc
    for k in range(3):
        a = k * 2.094
        hz.cyl(tag + 'leg%d' % k, (x + math.cos(a) * 0.9, y + math.sin(a) * 0.9, z + h / 2), 0.08, h, st, 6)
    for i in range(14):
        zz = z + i * h / 14
        hz.cyl(tag + 'ring%d' % i, (x, y, zz), 0.95, 0.06, st, 3)
    red = hz.mat_emit(tag + 'red', (1, 0.05, 0.02), 60)
    return hz.sphere(tag + 'beacon', (x, y, z + h + 0.3), 0.35, red)


def sky_world(top=(0.25, 0.42, 0.75), horizon=(0.95, 0.62, 0.38), strength=1.0):
    """gradient sky (horizon warm, zenith blue) as world background + light"""
    w = bpy.context.scene.world
    n, l = w.node_tree.nodes, w.node_tree.links
    bg = n['Background']
    tc = n.new('ShaderNodeTexCoord')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(tc.outputs['Generated'], sep.inputs[0])
    rmp = n.new('ShaderNodeValToRGB')
    rmp.color_ramp.elements[0].position = 0.5
    rmp.color_ramp.elements[0].color = tuple(horizon) + (1,)
    rmp.color_ramp.elements[1].position = 0.75
    rmp.color_ramp.elements[1].color = tuple(top) + (1,)
    l.new(sep.outputs['Z'], rmp.inputs[0])
    l.new(rmp.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    return bg


# ------------------------------------------------------------------ props
def print_card(name, img, loc, w=0.15, h=None, rot=(0, 0, 0), border=0.012, bottom=None, aspect=0.75, paper=(0.9, 0.88, 0.82)):
    """a printed photo (or a polaroid when bottom is set): paper card + image, lying in its local XY plane facing +Z"""
    h = h or w * aspect
    bottom = border if bottom is None else bottom
    root = D.objects.new(name, None); hz.link(root)
    root.location = loc; root.rotation_euler = rot
    pm = D.materials.get('printpaper') or hz.mat('printpaper', paper, 0.55)
    W, H = w + 2 * border, h + border + bottom
    card = hz.cube(name + '_card', (0, -(bottom - border) / 2, 0), (W, H, 0.0012), pm)
    card.parent = root
    im = hz.mat_image(name + '_img', img, rough=0.3, coat=0.6) if isinstance(img, str) else img
    pic = hz.plane(name + '_pic', (0, 0, 0.0007), (w, h), im)
    pic.parent = root
    return root


def room_shell(tag, x0, x1, y0, y1, h, wall_m, floor_m, ceil_m=None, front=False, skip=()):
    """floor + walls (+ceiling). Walls are boxes 0.1 thick outside the interval."""
    hz.cube(tag + 'floor', ((x0 + x1) / 2, (y0 + y1) / 2, -0.05), (x1 - x0 + 0.2, y1 - y0 + 0.2, 0.1), floor_m)
    if ceil_m:
        hz.cube(tag + 'ceil', ((x0 + x1) / 2, (y0 + y1) / 2, h + 0.05), (x1 - x0 + 0.2, y1 - y0 + 0.2, 0.1), ceil_m)
    walls = {'back': ((x0 + x1) / 2, y1 + 0.05, h / 2, x1 - x0 + 0.2, 0.1, h),
             'left': (x0 - 0.05, (y0 + y1) / 2, h / 2, 0.1, y1 - y0 + 0.2, h),
             'right': (x1 + 0.05, (y0 + y1) / 2, h / 2, 0.1, y1 - y0 + 0.2, h)}
    if front:
        walls['front'] = ((x0 + x1) / 2, y0 - 0.05, h / 2, x1 - x0 + 0.2, 0.1, h)
    out = {}
    for k, (x, y, z, sx, sy, sz) in walls.items():
        if k in skip:
            continue
        out[k] = hz.cube(tag + 'wall_' + k, (x, y, z), (sx, sy, sz), wall_m)
    hz.cube(tag + 'base_b', ((x0 + x1) / 2, y1 - 0.01, 0.06), (x1 - x0, 0.03, 0.12), hz.mat(tag + 'basem', (0.85, 0.83, 0.78), 0.5))
    return out


def hole(wall, name, loc, size):
    c = hz.cube(name, loc, size)
    bo = wall.modifiers.new(name, 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = c; bo.solver = 'EXACT'
    c.hide_render = True; c.hide_viewport = True
    return c


def window(tag, loc, w, h, facing_y=-1, frame_c=(0.88, 0.87, 0.82)):
    """window in a back wall (opening must already be cut), panes + mullions + sill"""
    x, y, z = loc
    fm = hz.mat(tag + 'wfr', frame_c, 0.5)
    for bx, bz, bw, bh in ((x, z + h / 2, w + 0.1, 0.07), (x, z - h / 2, w + 0.1, 0.07), (x - w / 2, z, 0.07, h), (x + w / 2, z, 0.07, h), (x, z, 0.04, h), (x, z, w, 0.04)):
        hz.cube(tag + 'wf%g%g%g' % (bx, bz, bw), (bx, y, bz), (bw, 0.12, bh), fm)
    hz.cube(tag + 'sill', (x, y + 0.08 * facing_y, z - h / 2 - 0.04), (w + 0.25, 0.18, 0.05), fm)
    g = hz.cube(tag + 'pane', (x, y, z), (w, 0.01, h), hz.mat_glass(tag + 'wg', (0.9, 0.95, 1.0), 0.01))
    g.visible_shadow = False
    return g


def lamp(tag, loc, shade_c=(0.95, 0.75, 0.45), energy=30, on=True):
    x, y, z = loc
    hz.cyl(tag + 'lbase', (x, y, z + 0.02), 0.07, 0.04, hz.mat(tag + 'lb', (0.3, 0.2, 0.1), 0.4, metal=0.5), 16)
    hz.cyl(tag + 'lpole', (x, y, z + 0.18), 0.012, 0.32, hz.mat(tag + 'lp', (0.6, 0.45, 0.2), 0.3, metal=1.0), 8)
    sm = hz.mat(tag + 'shade', shade_c, 0.8, emit=shade_c, emit_str=2.0 if on else 0.0)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.13, radius2=0.08, depth=0.16, end_fill_type='NOTHING', location=(x, y, z + 0.38))
    s = bpy.context.object; s.name = tag + 'lshade'; s.data.materials.append(sm)
    s.modifiers.new('sol', 'SOLIDIFY').thickness = 0.004
    l = hz.light('POINT', tag + 'lbulb', (x, y, z + 0.36), energy if on else 0, (1, 0.62, 0.32), 0.05)
    return l, sm


# ------------------------------------------------------------------ BEDROOM (x -2..2, y 0..4.5, h 2.6)
def bedroom(tag='b', kid_posters=True):
    wall = hz.mat_wallpaper(tag + 'wp', (0.2, 0.28, 0.42), (0.12, 0.17, 0.28), 9.0, 0.35)
    floor = hz.mat_wood(tag + 'fl', (0.3, 0.19, 0.1), (0.14, 0.08, 0.04), plank=5.0)
    W = room_shell(tag, -2, 2, 0, 4.5, 2.6, wall, floor, hz.mat(tag + 'ceilm', (0.7, 0.7, 0.72), 0.9))
    hole(W['back'], tag + 'winhole', (-0.6, 4.55, 1.5), (1.1, 0.4, 1.2))
    window(tag, (-0.6, 4.55, 1.5), 1.1, 1.2)
    # curtains
    cm = fabric_simple(tag + 'cur', (0.55, 0.16, 0.12))
    for sx in (-1, 1):
        hz.cube(tag + 'curt%d' % sx, (-0.6 + sx * 0.72, 4.42, 1.45), (0.32, 0.06, 1.7), cm, bevel=0.02)
    hz.cyl(tag + 'rod', (-0.6, 4.42, 2.32), 0.015, 2.0, hz.mat(tag + 'rodm', (0.2, 0.15, 0.1), 0.4, metal=0.6), 8, rot=(0, R(90), 0))
    # door in the right wall (x=2) at y=1.0 with a gap at the bottom and warm hall light behind
    hole(W['right'], tag + 'doorhole', (2.05, 1.0, 1.02), (0.4, 0.9, 2.04))
    dm = hz.mat(tag + 'doorm', (0.82, 0.8, 0.74), 0.45)
    door = hz.cube(tag + 'door', (2.03, 1.0, 1.035), (0.05, 0.86, 1.99), dm, bevel=0.01)
    for z in (0.5, 1.4):
        hz.cube(tag + 'dpanel%g' % z, (1.995, 1.0, z), (0.02, 0.6, 0.62), dm, bevel=0.01)
    hz.sphere(tag + 'dknob', (1.98, 1.33, 1.0), 0.03, hz.mat(tag + 'brass', (0.8, 0.6, 0.25), 0.25, metal=1.0), seg=12)
    for ty in (0.53, 1.47):
        hz.cube(tag + 'dtrim%g' % ty, (1.99, ty, 1.05), (0.03, 0.06, 2.1), hz.mat(tag + 'trimm', (0.85, 0.84, 0.8), 0.5))
    hz.cube(tag + 'hallfloor', (2.6, 1.0, -0.05), (1.2, 2.0, 0.1), floor)
    hall = hz.light('AREA', tag + 'hall', (2.5, 1.0, 0.25), 0, (1, 0.6, 0.3), 0.5, rot=(0, R(90), 0))
    # bed (head at x=-2) along the left wall, y 2.6..3.6
    wood = hz.mat_wood(tag + 'bedw', (0.36, 0.22, 0.12), (0.18, 0.1, 0.05), plank=3.0)
    hz.cube(tag + 'bedframe', (-1.0, 3.1, 0.2), (2.05, 1.1, 0.3), wood, bevel=0.02)
    hz.cube(tag + 'headb', (-1.98, 3.1, 0.6), (0.08, 1.15, 1.1), wood, bevel=0.03)
    hz.cube(tag + 'footb', (0.0, 3.1, 0.42), (0.07, 1.15, 0.6), wood, bevel=0.03)
    hz.cube(tag + 'mattress', (-1.0, 3.1, 0.45), (1.95, 1.0, 0.2), hz.mat(tag + 'mat', (0.9, 0.9, 0.88), 0.8), bevel=0.06)
    quilt = fabric_simple(tag + 'quilt', (0.12, 0.3, 0.55), checker=(0.85, 0.8, 0.6))
    q = hz.cube(tag + 'quilt', (-0.75, 3.1, 0.6), (1.5, 1.08, 0.12), quilt, bevel=0.05)
    pil = hz.cube(tag + 'pillow', (-1.68, 3.1, 0.62), (0.4, 0.7, 0.14), hz.mat(tag + 'pilm', (0.92, 0.92, 0.95), 0.8), bevel=0.06)
    # nightstand + lamp + clock
    hz.cube(tag + 'nstand', (-1.75, 4.15, 0.28), (0.45, 0.45, 0.56), wood, bevel=0.02)
    lamp_l, shade = lamp(tag, (-1.8, 4.2, 0.56), energy=25)
    hz.cube(tag + 'clock', (-1.6, 4.05, 0.62), (0.14, 0.07, 0.09), hz.mat(tag + 'clk', (0.05, 0.05, 0.06), 0.3), bevel=0.01)
    hz.cube(tag + 'clockface', (-1.6, 4.012, 0.625), (0.1, 0.002, 0.05), hz.mat_emit(tag + 'clkf', (1, 0.1, 0.05), 6))
    # desk + chair + shelf + rug + toys + posters
    hz.cube(tag + 'desk', (1.4, 4.1, 0.72), (1.1, 0.55, 0.05), wood, bevel=0.01)
    for dx in (-0.5, 0.5):
        hz.cube(tag + 'dleg%g' % dx, (1.4 + dx, 4.1, 0.36), (0.05, 0.5, 0.72), wood)
    hz.cube(tag + 'books', (1.15, 4.25, 0.84), (0.3, 0.2, 0.2), hz.mat(tag + 'bk', (0.6, 0.15, 0.1), 0.6), bevel=0.01)
    hz.cube(tag + 'rug', (0.3, 2.2, 0.005), (1.8, 1.3, 0.01), fabric_simple(tag + 'rugm', (0.55, 0.35, 0.12), checker=(0.4, 0.12, 0.1)))
    hz.cube(tag + 'shelf', (0.6, 4.4, 1.7), (1.0, 0.2, 0.04), wood)
    for i, c in enumerate(((0.9, 0.7, 0.1), (0.2, 0.6, 0.3), (0.8, 0.3, 0.5))):
        hz.cube(tag + 'toy%d' % i, (0.25 + i * 0.32, 4.4, 1.8), (0.14, 0.14, 0.16), hz.mat(tag + 'toym%d' % i, c, 0.5), bevel=0.03)
    hz.sphere(tag + 'ball', (0.9, 1.6, 0.11), 0.11, hz.mat(tag + 'ballm', (0.85, 0.2, 0.15), 0.4))
    if kid_posters:
        for i, (x, c) in enumerate(((0.9, (0.95, 0.6, 0.15)), (1.55, (0.3, 0.55, 0.85)))):
            hz.cube(tag + 'poster%d' % i, (x, 4.49, 1.55), (0.5, 0.01, 0.7), hz.mat(tag + 'post%d' % i, c, 0.7))
            hz.cube(tag + 'postr%d' % i, (x, 4.48, 1.6), (0.3, 0.01, 0.3), hz.mat(tag + 'postc%d' % i, tuple(1 - v * 0.6 for v in c), 0.7))
    # moonlight through the window + a cool fill
    moon = hz.light('AREA', tag + 'moon', (-0.6, 5.2, 2.2), 200, (0.45, 0.6, 1.0), 1.2, rot=(R(-60), 0, 0))
    fill = hz.light('AREA', tag + 'fill', (0, 1.0, 2.5), 6, (0.4, 0.5, 0.9), 2.5)
    return dict(lamp=lamp_l, shade=shade, hall=hall, moon=moon, fill=fill, quilt=q, door=door)


def fabric_simple(name, color, checker=None, scale=6.0):
    m = hz.mat(name, color, 0.85)
    if checker:
        n, l = hz._nodes(m)
        ch = n.new('ShaderNodeTexChecker'); ch.inputs['Scale'].default_value = scale
        ch.inputs['Color1'].default_value = tuple(color) + (1,); ch.inputs['Color2'].default_value = tuple(checker) + (1,)
        tc = n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Object'], ch.inputs['Vector'])
        l.new(ch.outputs['Color'], hz._bsdf(m).inputs['Base Color'])
    return m


# ------------------------------------------------------------------ KITCHEN (x -2.5..2.5, y 0..4, h 2.6)
def kitchen(tag='k'):
    wall = hz.mat_wallpaper(tag + 'wp', (0.62, 0.55, 0.32), (0.5, 0.42, 0.2), 6.0, 0.2)
    floor = fabric_simple(tag + 'tile', (0.85, 0.82, 0.75), checker=(0.25, 0.35, 0.4), scale=14)
    W = room_shell(tag, -2.5, 2.5, 0, 4, 2.6, wall, floor, hz.mat(tag + 'ceilm', (0.9, 0.9, 0.88), 0.9))
    hole(W['back'], tag + 'winhole', (-0.6, 4.05, 1.55), (1.2, 0.4, 0.9))
    window(tag, (-0.6, 4.05, 1.55), 1.2, 0.9)
    cab = hz.mat(tag + 'cab', (0.32, 0.5, 0.45), 0.5)
    top = hz.mat_plaster(tag + 'top', (0.85, 0.84, 0.8), 0.3, 0.2, 10)
    for x in (-2.0, -1.2, 0.6, 1.4) if False else (-2.0, -1.4, 0.2, 0.8):
        hz.cube(tag + 'lcab%g' % x, (x, 3.7, 0.44), (0.58, 0.58, 0.86), cab, bevel=0.01)
        hz.cube(tag + 'lknob%g' % x, (x + 0.2, 3.405, 0.75), (0.1, 0.02, 0.02), hz.mat(tag + 'knob', (0.8, 0.75, 0.6), 0.3, metal=1))
    hz.cube(tag + 'counter', (-0.6, 3.7, 0.9), (3.4, 0.64, 0.05), top)
    for x in (-2.0, 0.6):
        hz.cube(tag + 'ucab%g' % x, (x, 3.82, 2.0), (0.9, 0.35, 0.7), cab, bevel=0.01)
    # fridge (front face y=3.35) right of the counter
    fr = hz.mat(tag + 'fridge', (0.86, 0.88, 0.86), 0.25, coat=0.6)
    hz.cube(tag + 'fridge', (1.75, 3.65, 0.95), (0.85, 0.7, 1.9), fr, bevel=0.05)
    hz.cube(tag + 'fsplit', (1.75, 3.298, 1.25), (0.8, 0.006, 0.012), hz.mat(tag + 'fsp', (0.5, 0.5, 0.5), 0.4))
    hz.cube(tag + 'fhandle', (1.42, 3.27, 1.55), (0.03, 0.05, 0.4), hz.mat(tag + 'fh', (0.7, 0.7, 0.72), 0.2, metal=1))
    for i, (x, z, c) in enumerate(((1.95, 1.75, (0.9, 0.2, 0.2)), (2.0, 1.0, (0.2, 0.6, 0.9)), (1.6, 0.7, (0.95, 0.8, 0.1)))):
        hz.sphere(tag + 'mag%d' % i, (x, 3.29, z), 0.025, hz.mat(tag + 'magm%d' % i, c, 0.3), scale=(1, 0.5, 1))
    # table + chairs + clock + kettle + plant
    wood = hz.mat_wood(tag + 'tw', (0.45, 0.28, 0.14), (0.25, 0.14, 0.06), plank=4.0)
    hz.cyl(tag + 'table', (-0.4, 1.7, 0.74), 0.6, 0.05, wood, 40)
    hz.cyl(tag + 'tleg', (-0.4, 1.7, 0.37), 0.06, 0.72, wood, 16)
    cl = hz.mat(tag + 'cloth', (0.9, 0.3, 0.3), 0.8)
    for i, (x, y) in enumerate(((-1.25, 1.7), (0.45, 1.7), (-0.4, 2.55))):
        hz.cube(tag + 'chair%d' % i, (x, y, 0.45), (0.42, 0.42, 0.05), wood, bevel=0.01)
        for dx in (-0.17, 0.17):
            for dy in (-0.17, 0.17):
                hz.cube(tag + 'cl%d%g%g' % (i, dx, dy), (x + dx, y + dy, 0.22), (0.04, 0.04, 0.45), wood)
    hz.cyl(tag + 'clock', (1.0, 3.98, 2.15), 0.17, 0.04, hz.mat(tag + 'clkm', (0.95, 0.94, 0.9), 0.4), 32, rot=(R(90), 0, 0))
    hz.cyl(tag + 'clockrim', (1.0, 3.99, 2.15), 0.19, 0.03, hz.mat(tag + 'clkr', (0.6, 0.15, 0.1), 0.4), 32, rot=(R(90), 0, 0))
    hz.cyl(tag + 'kettle', (-1.6, 3.7, 1.03), 0.1, 0.2, hz.mat(tag + 'ket', (0.8, 0.15, 0.1), 0.25, coat=0.6), 24)
    hz.cyl(tag + 'pot', (-0.6, 4.02, 1.08), 0.07, 0.12, hz.mat(tag + 'potm', (0.7, 0.35, 0.2), 0.7), 16)
    hz.sphere(tag + 'plant', (-0.6, 4.02, 1.2), 0.12, hz.mat(tag + 'plm', (0.1, 0.35, 0.08), 0.7))
    sun = hz.light('AREA', tag + 'sunwin', (-0.6, 5.5, 2.6), 400, (1.0, 0.82, 0.6), 1.0, rot=(R(-55), 0, 0))
    fill = hz.light('AREA', tag + 'fill', (0, 0.5, 2.4), 25, (0.85, 0.9, 1.0), 3.0)
    return dict(sun=sun, fill=fill)


# ------------------------------------------------------------------ PELL PHOTO (x -3..3, y 0..5, h 2.8)
def photo_shop(tag='s', wall_imgs=()):
    wall = hz.mat_wallpaper(tag + 'wp', (0.35, 0.12, 0.1), (0.22, 0.07, 0.06), 8.0, 0.6)
    floor = hz.mat_wood(tag + 'fl', (0.28, 0.17, 0.09), (0.12, 0.07, 0.03), plank=7.0)
    W = room_shell(tag, -3, 3, 0, 5, 2.8, wall, floor, hz.mat(tag + 'ceilm', (0.3, 0.27, 0.24), 0.9))
    wood = hz.mat_wood(tag + 'cw', (0.3, 0.15, 0.07), (0.14, 0.06, 0.03), plank=5.0)
    # counter across the room
    hz.cube(tag + 'counter', (-0.4, 2.0, 0.5), (3.6, 0.7, 1.0), wood, bevel=0.02)
    hz.cube(tag + 'ctop', (-0.4, 2.0, 1.02), (3.7, 0.78, 0.05), hz.mat(tag + 'ctopm', (0.12, 0.1, 0.09), 0.3, coat=0.5))
    # wall of town photos on the back wall
    fm = hz.mat(tag + 'frm', (0.08, 0.06, 0.04), 0.4)
    gold = hz.mat(tag + 'gold', (0.7, 0.5, 0.2), 0.3, metal=1.0)
    rng = random.Random(3)
    k = 0
    for row in range(4):
        for col in range(8):
            if not wall_imgs:
                break
            if (row, col) == (1, 4):        # reserved for the hero frame
                continue
            x = -2.55 + col * 0.72 + (rng.random() - .5) * 0.08
            z = 1.0 + row * 0.42 + (rng.random() - .5) * 0.05
            w = 0.42 + rng.random() * 0.12
            img = wall_imgs[k % len(wall_imgs)]; k += 1
            hz.frame_picture(tag + 'wp%d_%d' % (row, col), (x, 4.93, z), w, w * 0.75, hz.mat_image(tag + 'wpi%d_%d' % (row, col), img, 0.4) if isinstance(img, str) else img,
                             gold if (row + col) % 3 == 0 else fm, depth=0.025, border=0.025, facing='-Y', tilt=R((rng.random() - .5) * 3))
    if wall_imgs:
        hz.frame_picture(tag + 'hero', (0.33, 4.93, 1.42), 0.62, 0.465, hz.mat_image(tag + 'heroi', wall_imgs[2], 0.4), gold, depth=0.03, border=0.03, facing='-Y')
    # archive drawers (left wall)
    for i in range(3):
        for j in range(4):
            hz.cube(tag + 'drw%d%d' % (i, j), (-2.75, 0.8 + i * 0.5, 0.3 + j * 0.38), (0.45, 0.46, 0.34), wood, bevel=0.01)
            hz.cube(tag + 'dlab%d%d' % (i, j), (-2.52, 0.8 + i * 0.5, 0.36 + j * 0.38), (0.01, 0.12, 0.06), hz.mat(tag + 'lab', (0.85, 0.82, 0.7), 0.6))
    # old cameras on a shelf (right wall)
    hz.cube(tag + 'shelf', (2.8, 2.5, 1.55), (0.35, 2.4, 0.04), wood)
    blk = hz.mat(tag + 'camb', (0.03, 0.03, 0.03), 0.35, coat=0.3)
    chrome = hz.mat(tag + 'chr', (0.7, 0.7, 0.72), 0.15, metal=1.0)
    for i in range(4):
        y = 1.6 + i * 0.6
        hz.cube(tag + 'oc%d' % i, (2.8, y, 1.66), (0.14, 0.24, 0.16), blk, bevel=0.01)
        hz.cyl(tag + 'ol%d' % i, (2.68, y, 1.66), 0.05, 0.1, chrome, 16, rot=(0, R(90), 0))
    # darkroom doorway with a red glow (back right)
    hole(W['back'], tag + 'drhole', (2.2, 5.05, 1.0), (0.85, 0.4, 2.0))
    hz.cube(tag + 'drroom', (2.2, 5.6, 1.0), (1.2, 0.05, 2.0), hz.mat(tag + 'drw', (0.2, 0.02, 0.02), 0.9))
    red = hz.light('POINT', tag + 'red', (2.2, 5.35, 1.9), 60, (1, 0.05, 0.02), 0.1)
    # hanging bulbs
    bulbs = []
    for x in (-1.6, 0.4):
        hz.cyl(tag + 'cord%g' % x, (x, 2.2, 2.55), 0.005, 0.5, blk, 6)
        hz.sphere(tag + 'bulb%g' % x, (x, 2.2, 2.27), 0.06, hz.mat_emit(tag + 'bm%g' % x, (1, 0.7, 0.4), 25))
        bulbs.append(hz.light('POINT', tag + 'bl%g' % x, (x, 2.2, 2.2), 40, (1, 0.62, 0.32), 0.08))
    # burn bucket on the counter end + its fire light
    hz.cyl(tag + 'bucket', (1.2, 2.0, 1.17), 0.13, 0.26, hz.mat(tag + 'bk', (0.25, 0.25, 0.27), 0.4, metal=0.9), 24)
    coals = hz.mat_emit(tag + 'coal', (1, 0.35, 0.05), 0)
    hz.cyl(tag + 'coals', (1.2, 2.0, 1.27), 0.115, 0.02, coals, 24)
    fire = hz.light('POINT', tag + 'fire', (1.2, 2.0, 1.45), 0, (1, 0.45, 0.1), 0.08)
    flames = []
    fm_ = hz.mat_emit(tag + 'flamem', (1, 0.42, 0.08), 18)
    for i, (dx, dy, hh) in enumerate(((0, 0, 0.2), (0.05, 0.03, 0.14), (-0.05, -0.02, 0.16))):
        import bmesh
        bm = hz._bm()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.045, radius2=0.0, depth=hh, calc_uvs=True)
        f = hz._obj(tag + 'flame%d' % i, bm, (1.2 + dx, 2.0 + dy, 1.28 + hh / 2), (0, 0, 0), True)
        f.data.materials.append(fm_)
        f.visible_shadow = False
        flames.append(f)
    # loupe + light box on the counter
    lb = hz.cube(tag + 'lightbox', (-0.6, 2.0, 1.06), (0.5, 0.36, 0.03), hz.mat_emit(tag + 'lbm', (0.95, 0.95, 1.0), 1.1))
    # shop window light (front, the street outside at dusk)
    win = hz.light('AREA', tag + 'street', (0, -1.5, 2.0), 300, (0.5, 0.6, 1.0), 4.0, rot=(R(70), 0, 0))
    return dict(red=red, bulbs=bulbs, fire=fire, coals=coals, win=win, flames=flames)


# ------------------------------------------------------------------ v3 street kit (owner brief 2026-12-30: premium outdoor environments)
def _foliage(name, loc, rad, m, strength=0.35, scale=(1, 1, 1), noise=0.45, sub=3):
    f = hz.icosphere(name, loc, rad, sub=sub)
    f.scale = scale
    dm = f.modifiers.new('d', 'DISPLACE')
    tex = D.textures.new(name + 't', 'CLOUDS'); tex.noise_scale = noise; tex.noise_depth = 3
    dm.texture = tex; dm.strength = strength
    f.data.materials.append(m)
    return f


def leaf_mat(name, col, var=0.35):
    """leaf clusters: two-tone noise + leaf-size bump + slight translucency"""
    m = hz.mat(name, col, 0.7)
    n, l = m.node_tree.nodes, m.node_tree.links
    b = hz._bsdf(m)
    vo = n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 38
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.5
    cr = hz._ramp(m, nz.outputs['Fac'], [(0.35, tuple(c * (1 - var) for c in col)), (0.7, tuple(min(1, c * (1 + var)) for c in col))])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 0.35
    l.new(cr, mx.inputs['A']); l.new(vo.outputs['Color'], mx.inputs['B'])
    l.new(mx.outputs['Result'], b.inputs['Base Color'])
    hz._bump(m, vo.outputs['Distance'], 0.5, 0.02)
    if 'Subsurface Weight' in b.inputs:
        b.inputs['Subsurface Weight'].default_value = 0.08
    return m


def street(tag='st', length=60, y=-4.5, width=6.0, night=True):
    """asphalt with dashed centre line + edge lines, gutters, curbs both sides, sidewalk slabs with joints, grass verge"""
    hz.cube(tag + 'asph', (0, y, 0.005), (length, width, 0.01), hz.mat_plaster(tag + 'asphM', (0.055, 0.055, 0.06), 0.75, 0.45, 30))
    yel = hz.mat(tag + 'yel', (0.75, 0.55, 0.06), 0.6); wht = hz.mat(tag + 'wht', (0.72, 0.72, 0.7), 0.6)
    for i in range(int(length / 3)):
        hz.cube(tag + 'dash%d' % i, (-length / 2 + 1.5 + i * 3, y, 0.012), (1.6, 0.12, 0.004), yel)
    for s in (-1, 1):
        hz.cube(tag + 'edge%d' % s, (0, y + s * (width / 2 - 0.35), 0.012), (length, 0.1, 0.004), wht)
        cy = y + s * (width / 2 + 0.12)
        hz.cube(tag + 'curb%d' % s, (0, cy, 0.075), (length, 0.24, 0.15), hz.mat_plaster(tag + 'curbm', (0.48, 0.47, 0.45), 0.8, 0.4, 10), bevel=0.02)
        sy = cy + s * 1.0
        sw = hz.mat_plaster(tag + 'swalk', (0.42, 0.41, 0.39), 0.85, 0.5, 14)
        jt = hz.mat(tag + 'joint', (0.16, 0.16, 0.15), 0.9)
        hz.cube(tag + 'sw%d' % s, (0, sy, 0.07), (length, 1.6, 0.14), sw)
        for i in range(int(length / 1.6)):
            hz.cube(tag + 'swj%d_%d' % (s, i), (-length / 2 + i * 1.6, sy, 0.141), (0.03, 1.6, 0.002), jt)
        hz.cube(tag + 'verge%d' % s, (0, sy + s * 1.3, 0.05), (length, 1.0, 0.1), hz.mat_plaster(tag + 'verg', (0.07, 0.13, 0.035), 0.95, 0.5, 20))


def hedge(tag, loc, length, h=0.9, d=0.7, col=(0.05, 0.14, 0.04), axis='x'):
    """trimmed hedge: a bevelled block + lumpy foliage skin"""
    m = leaf_mat(tag + 'hm', col)
    L = length; n = max(2, int(L / 0.7))
    for i in range(n):
        u = -L / 2 + (i + 0.5) * L / n
        p = (loc[0] + (u if axis == 'x' else 0), loc[1] + (0 if axis == 'x' else u), loc[2] + h / 2)
        sc = (L / n * 0.85, d / 2, h / 2) if axis == 'x' else (d / 2, L / n * 0.85, h / 2)
        _foliage(tag + 'hg%d' % i, p, 1.0, m, strength=0.12, scale=sc, noise=0.25)


def bush(tag, loc, r=0.55, col=(0.06, 0.16, 0.05), flowers=None, seed=1):
    rng = random.Random(seed)
    m = leaf_mat(tag + 'bm', col)
    for j in range(3):
        _foliage(tag + 'b%d' % j, (loc[0] + (rng.random() - .5) * r, loc[1] + (rng.random() - .5) * r, loc[2] + r * (0.6 + 0.3 * j / 2)), r * (0.8 - 0.12 * j), m, strength=0.25 * r, noise=0.3)
    if flowers:
        fm = hz.mat(tag + 'fl', flowers, 0.5)
        for i in range(14):
            a = rng.random() * 6.28; e = rng.random() * 1.2
            hz.sphere(tag + 'f%d' % i, (loc[0] + math.cos(a) * math.cos(e) * r * 0.95, loc[1] + math.sin(a) * math.cos(e) * r * 0.95, loc[2] + r * 0.6 + math.sin(e) * r * 0.8), 0.045, fm, seg=8)


def flower_bed(tag, loc, length, cols=((0.8, 0.15, 0.2), (0.9, 0.75, 0.2), (0.6, 0.3, 0.8)), seed=3):
    rng = random.Random(seed)
    hz.cube(tag + 'soil', (loc[0], loc[1], 0.03), (length, 0.6, 0.06), hz.mat_plaster(tag + 'soilm', (0.07, 0.045, 0.03), 0.95, 0.5, 20))
    stem = hz.mat(tag + 'stem', (0.05, 0.15, 0.04), 0.7)
    fms = [hz.mat(tag + 'pet%d' % i, c, 0.5) for i, c in enumerate(cols)]
    for i in range(int(length * 9)):
        x = loc[0] - length / 2 + rng.random() * length; y = loc[1] + (rng.random() - .5) * 0.5; h = 0.18 + rng.random() * 0.2
        hz.cyl(tag + 'st%d' % i, (x, y, h / 2), 0.008, h, stem, 5)
        hz.sphere(tag + 'fh%d' % i, (x, y, h), 0.035, fms[i % len(fms)], scale=(1, 1, 0.6), seg=8)


def hydrant(tag, loc, col=(0.65, 0.08, 0.05)):
    m = hz.mat(tag + 'hy', col, 0.35, coat=0.3); cap = hz.mat(tag + 'hyc', (0.75, 0.6, 0.15), 0.35, metal=0.6)
    x, y, z = loc
    hz.cyl(tag + 'hyb', (x, y, z + 0.3), 0.11, 0.6, m, 16)
    hz.cyl(tag + 'hyr', (x, y, z + 0.04), 0.15, 0.08, m, 16)
    hz.sphere(tag + 'hyt', (x, y, z + 0.6), 0.12, cap, scale=(1, 1, 0.7), seg=16)
    for a in (0, 180):
        hz.cyl(tag + 'hyn%d' % a, (x + 0.13 * math.cos(R(a)), y, z + 0.4), 0.045, 0.1, cap, 10, rot=(0, R(90), 0))
    hz.cyl(tag + 'hyf', (x, y - 0.13, z + 0.38), 0.06, 0.08, cap, 10, rot=(R(90), 0, 0))


def sign(tag, loc, text_='STOP', col=(0.7, 0.05, 0.04), rot_z=0.0, octagon=True):
    pole = hz.mat(tag + 'sp', (0.5, 0.5, 0.52), 0.4, metal=0.8)
    x, y, z = loc
    hz.cyl(tag + 'spole', (x, y, z + 1.2), 0.03, 2.4, pole, 8)
    face = hz.cyl(tag + 'sface', (x, y - 0.03, z + 2.35), 0.34, 0.025, hz.mat(tag + 'sfm', col, 0.4, coat=0.3), 8 if octagon else 24, rot=(R(90), 0, R(22.5) if octagon else 0), smooth=False)
    hz.cyl(tag + 'srim', (x, y - 0.025, z + 2.35), 0.36, 0.02, hz.mat(tag + 'srm', (0.85, 0.85, 0.85), 0.4), 8 if octagon else 24, rot=(R(90), 0, R(22.5) if octagon else 0), smooth=False)
    text(tag + 'stxt', text_, (x, y - 0.05, z + 2.35), 0.17, hz.mat(tag + 'stm', (0.95, 0.95, 0.95), 0.4), font=font('Oswald-Bold.ttf'))


def utility_poles(tag, xs, y=-1.2, h=8.5, sag=0.55):
    """wooden poles with a crossarm, insulators and sagging wires between them (tubes along catenaries)"""
    wood = hz.mat_wood(tag + 'pw', (0.22, 0.15, 0.1), (0.1, 0.07, 0.05), plank=8)
    wire = hz.mat(tag + 'wire', (0.02, 0.02, 0.02), 0.5)
    ins = hz.mat(tag + 'ins', (0.35, 0.45, 0.4), 0.2, transmission=0.3)
    for i, x in enumerate(xs):
        hz.cyl(tag + 'pole%d' % i, (x, y, h / 2), 0.13, h, wood, 12)
        hz.cube(tag + 'xarm%d' % i, (x, y, h - 0.5), (0.12, 1.8, 0.12), wood)
        for k in (-0.75, 0, 0.75):
            hz.cyl(tag + 'in%d_%g' % (i, k), (x, y + k, h - 0.36), 0.035, 0.16, ins, 8)
    import r6
    for i in range(len(xs) - 1):
        for k in (-0.75, 0, 0.75):
            pts = []
            for j in range(17):
                u = j / 16
                pts.append((xs[i] + (xs[i + 1] - xs[i]) * u, y + k, h - 0.28 - sag * 4 * u * (1 - u)))
            r6.tube(tag + 'w%d_%g' % (i, k), pts, 0.012, wire, nseg=6, caps=False, sub=0)


def house_details(tag, wall_c=(0.28, 0.42, 0.4), gutter_c=(0.85, 0.85, 0.82)):
    """gutters + downspouts, house number, foundation band, porch light fixture, welcome mat, hanging plant (house() local coords)"""
    gm = hz.mat(tag + 'gut', gutter_c, 0.4, metal=0.3)
    for sgn in (-1, 1):
        hz.cyl(tag + 'gutter%d' % sgn, (0, 10 + sgn * 3.15, 5.55), 0.09, 10.9, gm, 12, rot=(0, R(90), 0))
    for x in (-5.05, 5.05):
        hz.cyl(tag + 'down%g' % x, (x, 6.88, 2.8), 0.06, 5.5, gm, 10)
        hz.cube(tag + 'dshoe%g' % x, (x, 6.7, 0.1), (0.14, 0.4, 0.1), gm)
    hz.cube(tag + 'found', (0, 6.97, 0.2), (10.05, 0.06, 0.4), hz.mat_plaster(tag + 'fnd', (0.36, 0.34, 0.31), 0.9, 0.5, 9))
    text(tag + 'num', '1408', (-1.0, 6.88, 2.25), 0.18, hz.mat(tag + 'numm', (0.75, 0.6, 0.25), 0.3, metal=1.0))
    blk = hz.mat(tag + 'fix', (0.04, 0.04, 0.045), 0.4, metal=0.6)
    hz.cube(tag + 'fixb', (0.85, 6.9, 2.6), (0.16, 0.06, 0.26), blk)
    hz.cube(tag + 'fixc', (0.85, 6.8, 2.75), (0.22, 0.2, 0.04), blk)
    hz.cube(tag + 'mat', (0, 6.55, 0.52), (0.9, 0.55, 0.02), hz.mat_plaster(tag + 'matm', (0.3, 0.18, 0.08), 0.95, 0.5, 30))
    pot = hz.mat(tag + 'pot', (0.45, 0.2, 0.1), 0.7)
    for px in (-1.8, 1.8):
        hz.cyl(tag + 'pot%g' % px, (px, 5.2, 0.68), 0.18, 0.3, pot, 14)
        bush(tag + 'pl%g' % px, (px, 5.2, 0.7), r=0.22, col=(0.06, 0.18, 0.05), flowers=(0.85, 0.3, 0.45), seed=int(px * 10))
