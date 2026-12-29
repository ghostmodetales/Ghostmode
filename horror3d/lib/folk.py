"""ASHWOOD FOLK: original stylised 3D characters for the "In this town" series (bpy 5.0.1, Cycles).
Chunky rounded bodies with real joints (neck, shoulders, elbows, hips, knees), sculpted hair, fabric
materials and a drawn expression atlas (faces.py) wrapped onto the head with a shrinkwrapped shell.
Design language: cute, readable humans  vs  detailed, realistic, uncanny entities (the Guest).
Everything is keyframed (seek-safe for chunked cloud renders). Origin at the feet, faces -Y.
"""
import bpy, math, os
from mathutils import Vector, Matrix, Euler
import hz
from hz import T, D

R = math.radians
EXPR = ['neutral', 'smile', 'happy', 'worried', 'scared', 'shock', 'sad', 'angry',
        'suspicious', 'blink', 'talk_a', 'talk_o', 'look_l', 'look_r', 'terrified', 'relief']
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'itt', 'assets')


def rbox(name, size, m, round_=0.3, sub=2):
    """rounded box centred on its own origin. round_ = bevel as a fraction of the smallest dimension"""
    o = hz.cube(name, (0, 0, 0), size, m)
    b = o.modifiers.new('bev', 'BEVEL')
    b.width = min(size) * round_
    b.segments = 4
    b.limit_method = 'NONE'
    s = o.modifiers.new('sub', 'SUBSURF')
    s.levels = 0
    s.render_levels = sub
    o.data.shade_smooth()
    return o


def empty(name, parent=None, loc=(0, 0, 0)):
    e = D.objects.new(name, None)
    hz.link(e)
    e.empty_display_size = 0.05
    e.parent = parent
    e.location = loc
    e.rotation_mode = 'XYZ'
    return e


def put(o, parent, loc, rot=(0, 0, 0)):
    o.parent = parent
    o.location = loc
    o.rotation_euler = rot
    return o


def fabric(name, color, rough=0.85, scale=160.0, bump=0.25, sheen=0.12):
    """woven cloth: colour jitter + fine weave bump + sheen"""
    m = hz.mat(name, color, rough)
    n, l = hz._nodes(m)
    b = hz._bsdf(m)
    try:
        b.inputs['Sheen Weight'].default_value = sheen
    except KeyError:
        pass
    tc = n.new('ShaderNodeTexCoord')
    w = n.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.inputs['Scale'].default_value = scale; w.inputs['Distortion'].default_value = 2
    w2 = n.new('ShaderNodeTexWave'); w2.wave_type = 'BANDS'; w2.bands_direction = 'Y'; w2.inputs['Scale'].default_value = scale; w2.inputs['Distortion'].default_value = 2
    no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 6
    l.new(tc.outputs['Object'], w.inputs['Vector']); l.new(tc.outputs['Object'], w2.inputs['Vector']); l.new(tc.outputs['Object'], no.inputs['Vector'])
    mx = n.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'
    l.new(w.outputs['Fac'], mx.inputs[0]); l.new(w2.outputs['Fac'], mx.inputs[1])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.002
    l.new(mx.outputs[0], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    hsv = n.new('ShaderNodeHueSaturation')
    hsv.inputs['Color'].default_value = tuple(color) + (1,)
    mr = n.new('ShaderNodeMapRange'); mr.inputs[3].default_value = 0.88; mr.inputs[4].default_value = 1.08
    l.new(no.outputs['Fac'], mr.inputs[0]); l.new(mr.outputs[0], hsv.inputs['Value'])
    l.new(hsv.outputs['Color'], b.inputs['Base Color'])
    return m


def skin_mat(name, color):
    m = hz.mat(name, color, 0.48, sss=0.12)
    return m


def face_mat(name, atlas):
    """atlas image, cell picked by a keyed Mapping location (constant interpolation)"""
    m = D.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.32
    b.inputs['Coat Weight'].default_value = 0.25
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping'); mp.name = 'cell'
    mp.inputs['Scale'].default_value = (0.25, 0.25, 1)
    im = n.new('ShaderNodeTexImage')
    im.image = D.images.load(atlas, check_existing=True)
    im.extension = 'CLIP'
    im.interpolation = 'Cubic'
    l.new(tc.outputs['UV'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], im.inputs['Vector'])
    l.new(im.outputs['Color'], b.inputs['Base Color']); l.new(im.outputs['Alpha'], b.inputs['Alpha'])
    return m


DESIGNS = {
    # proportions: leg, torso, head (m). colours linear-ish rgb
    'kid':  dict(leg=0.5, torso=0.46, head=0.42, w=0.48, skin=(0.82, 0.52, 0.36), top=(0.06, 0.2, 0.62), pants=(0.12, 0.14, 0.2),
                 shoe=(0.85, 0.85, 0.82), hair=('bob', (0.2, 0.08, 0.03)), atlas='face_kid.png', hoodie=True),
    'mom':  dict(leg=0.72, torso=0.58, head=0.42, w=0.5, skin=(0.86, 0.6, 0.45), top=(0.18, 0.34, 0.16), pants=(0.2, 0.15, 0.12),
                 shoe=(0.25, 0.12, 0.06), hair=('bun', (0.32, 0.12, 0.04)), atlas='face_mom.png', cardigan=True),
    'dad':  dict(leg=0.78, torso=0.64, head=0.44, w=0.6, skin=(0.78, 0.5, 0.34), top=(0.5, 0.06, 0.05), pants=(0.1, 0.12, 0.18),
                 shoe=(0.15, 0.08, 0.04), hair=('short', (0.1, 0.05, 0.025)), atlas='face_dad.png', flannel=True, beard=(0.1, 0.05, 0.025)),
    'pell': dict(leg=0.7, torso=0.6, head=0.44, w=0.56, skin=(0.8, 0.58, 0.46), top=(0.72, 0.7, 0.62), pants=(0.16, 0.13, 0.1),
                 shoe=(0.12, 0.06, 0.03), hair=('bald_ring', (0.62, 0.62, 0.64)), atlas='face_pell.png', vest=(0.24, 0.13, 0.06), glasses=True, bowtie=(0.45, 0.04, 0.05)),
}


def _ev(o, path, f):
    """value of a vector property at frame f from its f-curves (falls back to the static value)"""
    v = list(getattr(o, path))
    ad = o.animation_data
    if ad and ad.action:
        for fc in hz._fcurves(ad.action):
            if fc.data_path == path:
                v[fc.array_index] = fc.evaluate(f)
    return Vector(v)


class Folk:
    def __init__(self, name, design, loc=(0, 0, 0), rot_z=0.0, **over):
        d = dict(DESIGNS[design] if isinstance(design, str) else design)
        d.update(over)
        self.d, self.name = d, name
        nm = name
        L, Tr, Hd, W = d['leg'], d['torso'], d['head'], d['w']
        self.root = empty(nm, None, loc)
        self.root.rotation_euler = (0, 0, rot_z)
        top = fabric(nm + '_top', d['top'])
        pants = fabric(nm + '_pants', d['pants'], scale=220, bump=0.35)
        skin = skin_mat(nm + '_skin', d['skin'])
        shoe = hz.mat(nm + '_shoe', d['shoe'], 0.45, coat=0.3)
        self.mats = dict(top=top, pants=pants, skin=skin)
        # pelvis + torso
        self.pelvis = empty(nm + '_pelvis', self.root, (0, 0, L))
        tor = put(rbox(nm + '_torso', (W, W * 0.6, Tr), top, 0.32), self.pelvis, (0, 0, Tr / 2 - 0.02))
        self.torso = tor
        hip = put(rbox(nm + '_hips', (W * 0.96, W * 0.58, L * 0.22), pants, 0.35), self.pelvis, (0, 0, 0.0))
        # legs
        self.hip, self.knee = {}, {}
        lw = W * 0.4
        for s, x in (('L', -W * 0.24), ('R', W * 0.24)):
            h = empty(nm + '_hip' + s, self.pelvis, (x, 0, -0.02)); self.hip[s] = h
            put(rbox(nm + '_thigh' + s, (lw, lw * 1.05, L * 0.52), pants, 0.4), h, (0, 0, -L * 0.24))
            k = empty(nm + '_knee' + s, h, (0, 0, -L * 0.5)); self.knee[s] = k
            put(rbox(nm + '_shin' + s, (lw * 0.94, lw, L * 0.48), pants, 0.4), k, (0, 0, -L * 0.22))
            put(rbox(nm + '_shoe' + s, (lw * 1.08, lw * 1.55, L * 0.13), shoe, 0.45), k, (0, -lw * 0.22, -L * 0.45))
        # arms
        self.sho, self.elb, self.hand = {}, {}, {}
        aw = W * 0.3
        self.arm_l = (Tr * 0.44, Tr * 0.4 + aw * 0.42)
        for s, x in (('L', -(W / 2 + aw / 2 + 0.005)), ('R', W / 2 + aw / 2 + 0.005)):
            sh = empty(nm + '_sho' + s, self.pelvis, (x, 0, Tr - aw * 0.55)); self.sho[s] = sh
            put(rbox(nm + '_uarm' + s, (aw, aw, Tr * 0.5), top, 0.42), sh, (0, 0, -Tr * 0.2))
            e = empty(nm + '_elb' + s, sh, (0, 0, -Tr * 0.44)); self.elb[s] = e
            put(rbox(nm + '_farm' + s, (aw * 0.94, aw * 0.94, Tr * 0.44), top, 0.42), e, (0, 0, -Tr * 0.18))
            hd = empty(nm + '_wrist' + s, e, (0, 0, -Tr * 0.4)); self.hand[s] = hd
            put(rbox(nm + '_hand' + s, (aw * 0.92, aw * 0.7, aw * 1.0), skin, 0.45), hd, (0, 0, -aw * 0.42))
            put(rbox(nm + '_thumb' + s, (aw * 0.3, aw * 0.3, aw * 0.5), skin, 0.45), hd, (-math.copysign(aw * 0.42, x) * -1, -aw * 0.2, -aw * 0.25), (0, R(-15 if x > 0 else 15), 0))
        # neck + head
        self.neck = empty(nm + '_neck', self.pelvis, (0, 0, Tr + 0.01))
        put(hz.cyl(nm + '_neckc', (0, 0, 0), W * 0.16, 0.08, skin, 16), self.neck, (0, 0, 0.0))
        self.head = put(rbox(nm + '_head', (Hd * 1.02, Hd * 0.92, Hd), skin, 0.42, 3), self.neck, (0, 0, Hd / 2 + 0.03))
        self.headroot = self.head
        # face shell
        fm = face_mat(nm + '_face', os.path.join(ASSETS, d['atlas']))
        f = hz.grid(nm + '_faceshell', (0, 0, 0), (Hd * 0.98, Hd * 0.98), 40, 40, fm)
        f.data.transform(Matrix.Rotation(R(90), 4, 'X'))
        f.data.shade_smooth()
        put(f, self.head, (0, -Hd * 0.6, 0.0))
        sw = f.modifiers.new('wrap', 'SHRINKWRAP')
        sw.target = self.head
        sw.wrap_method = 'PROJECT'
        sw.use_project_y = True
        sw.use_negative_direction = True
        sw.use_positive_direction = True
        sw.offset = 0.0025
        self.face_map = fm.node_tree.nodes['cell']
        self.face_nt = fm.node_tree
        self.face(0, 'neutral')
        self._dress(d, top, skin)
        self._hair(d)

    # ------------------------------------------------------------ wardrobe
    def _dress(self, d, top, skin):
        nm, W, Tr, Hd = self.name, d['w'], d['torso'], d['head']
        if d.get('hoodie'):
            hood = fabric(nm + '_hood', tuple(c * 0.85 for c in d['top']))
            bpy.ops.mesh.primitive_torus_add(major_radius=W * 0.28, minor_radius=W * 0.085, location=(0, 0, 0))
            t = bpy.context.object; t.name = nm + '_hoodroll'; bpy.ops.object.shade_smooth(); t.data.materials.append(hood)
            t.scale = (1.15, 0.9, 1)
            put(t, self.pelvis, (0, W * 0.06, Tr - 0.005), (R(-12), 0, 0))
            put(rbox(nm + '_hoodback', (W * 0.62, W * 0.16, Tr * 0.42), hood, 0.45), self.pelvis, (0, W * 0.3, Tr * 0.78))
            put(rbox(nm + '_pocket', (W * 0.62, 0.025, Tr * 0.26), hood, 0.3), self.pelvis, (0, -W * 0.3, Tr * 0.28))
            wm = hz.mat(nm + '_string', (0.9, 0.9, 0.88), 0.6)
            for x in (-W * 0.09, W * 0.09):
                put(hz.cyl(nm + '_str', (0, 0, 0), 0.008, Tr * 0.3, wm, 8), self.pelvis, (x, -W * 0.31, Tr * 0.8))
            put(rbox(nm + '_cuffL', (W * 0.3, W * 0.3, 0.04), hood, 0.4), self.elb['L'], (0, 0, -Tr * 0.39))
            put(rbox(nm + '_cuffR', (W * 0.3, W * 0.3, 0.04), hood, 0.4), self.elb['R'], (0, 0, -Tr * 0.39))
        if d.get('cardigan'):
            under = fabric(nm + '_under', (0.85, 0.8, 0.7))
            put(rbox(nm + '_v', (W * 0.3, 0.02, Tr * 0.55), under, 0.3), self.pelvis, (0, -W * 0.305, Tr * 0.7))
            bm = hz.mat(nm + '_btn', (0.6, 0.45, 0.2), 0.3, metal=0.6)
            for i in range(4):
                put(hz.sphere(nm + '_btn%d' % i, (0, 0, 0), 0.012, bm, seg=12), self.pelvis, (W * 0.17, -W * 0.305, Tr * (0.15 + i * 0.12)))
        if d.get('flannel'):   # plaid via a second material mix: simple dark stripes
            m = top
            n, l = hz._nodes(m)
            b = hz._bsdf(m)
            ch = n.new('ShaderNodeTexChecker'); ch.inputs['Scale'].default_value = 9
            ch.inputs['Color1'].default_value = tuple(d['top']) + (1,); ch.inputs['Color2'].default_value = (0.06, 0.02, 0.02, 1)
            tc = n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Object'], ch.inputs['Vector'])
            mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 0.55
            src = b.inputs['Base Color'].links[0].from_socket
            l.new(src, mix.inputs['A']); l.new(ch.outputs['Color'], mix.inputs['B']); l.new(mix.outputs['Result'], b.inputs['Base Color'])
        if d.get('vest'):
            vm = fabric(nm + '_vest', d['vest'], scale=300)
            put(rbox(nm + '_vestf', (W * 1.04, W * 0.64, Tr * 0.72), vm, 0.3), self.pelvis, (0, 0, Tr * 0.36))
        if d.get('bowtie'):
            bt = hz.mat(nm + '_bow', d['bowtie'], 0.5)
            for sx in (-1, 1):
                put(rbox(nm + '_bow%d' % sx, (0.06, 0.03, 0.045), bt, 0.4), self.pelvis, (sx * 0.035, -W * 0.33, Tr * 0.95))
        if d.get('glasses'):
            gm = hz.mat(nm + '_rim', (0.05, 0.04, 0.03), 0.3, metal=0.5)
            for sx in (-1, 1):
                bpy.ops.mesh.primitive_torus_add(major_radius=Hd * 0.14, minor_radius=0.007, location=(0, 0, 0), rotation=(R(90), 0, 0))
                g = bpy.context.object; g.name = nm + '_lens%d' % sx; g.data.materials.append(gm)
                put(g, self.head, (sx * Hd * 0.22, -Hd * 0.5, Hd * 0.06), (R(90), 0, 0))
            put(hz.cyl(nm + '_bridge', (0, 0, 0), 0.006, Hd * 0.16, gm, 8), self.head, (0, -Hd * 0.5, Hd * 0.08), (0, R(90), 0))
        if d.get('beard'):
            bm = fabric(nm + '_beard', d['beard'], scale=400, bump=0.6)
            put(rbox(nm + '_beardb', (self.d['head'] * 0.9, Hd * 0.3, Hd * 0.3), bm, 0.45), self.head, (0, -Hd * 0.32, -Hd * 0.38))

    def _hair(self, d):
        style, c = d['hair']
        nm, Hd = self.name, d['head']
        hm = fabric(nm + '_hair', c, rough=0.6, scale=500, bump=0.8, sheen=0.8)
        h = self.head
        if style == 'tuft':       # messy chunky boy hair
            put(rbox(nm + '_hcap', (Hd * 1.08, Hd * 1.0, Hd * 0.32), hm, 0.45), h, (0, Hd * 0.02, Hd * 0.42))
            put(rbox(nm + '_hback', (Hd * 1.06, Hd * 0.3, Hd * 0.6), hm, 0.45), h, (0, Hd * 0.36, Hd * 0.15))
            for i, (x, z, ry, s) in enumerate([(-0.28, 0.5, -18, 1.0), (0.0, 0.56, 6, 1.15), (0.26, 0.5, 22, 0.95), (0.4, 0.38, 40, 0.8)]):
                put(rbox(nm + '_tuft%d' % i, (Hd * 0.34 * s, Hd * 0.3, Hd * 0.22 * s), hm, 0.48), h, (x * Hd, -Hd * 0.32, z * Hd), (R(-25), R(ry), 0))
            for sx in (-1, 1):
                put(rbox(nm + '_side%d' % sx, (Hd * 0.12, Hd * 0.5, Hd * 0.4), hm, 0.45), h, (sx * Hd * 0.51, Hd * 0.08, Hd * 0.22))
        elif style == 'bob':      # chin-length bob with a side-swept fringe (the narrator)
            put(rbox(nm + '_hcap', (Hd * 1.1, Hd * 1.04, Hd * 0.34), hm, 0.45), h, (0, Hd * 0.02, Hd * 0.42))
            put(rbox(nm + '_hback', (Hd * 1.1, Hd * 0.4, Hd * 0.95), hm, 0.45), h, (0, Hd * 0.34, Hd * 0.0))
            for sx in (-1, 1):
                put(rbox(nm + '_side%d' % sx, (Hd * 0.17, Hd * 0.78, Hd * 0.9), hm, 0.45), h, (sx * Hd * 0.53, Hd * 0.02, Hd * -0.02), (0, R(-sx * 4), 0))
            put(rbox(nm + '_fringe', (Hd * 0.78, Hd * 0.2, Hd * 0.22), hm, 0.48), h, (-Hd * 0.12, -Hd * 0.42, Hd * 0.4), (R(-8), R(-14), 0))
            put(rbox(nm + '_fringe2', (Hd * 0.34, Hd * 0.18, Hd * 0.2), hm, 0.48), h, (Hd * 0.3, -Hd * 0.42, Hd * 0.44), (R(-8), R(20), 0))
            put(rbox(nm + '_clip', (Hd * 0.16, Hd * 0.05, Hd * 0.06), hz.mat(nm + '_clipm', (0.9, 0.15, 0.2), 0.3), 0.4), h, (Hd * 0.38, -Hd * 0.46, Hd * 0.3), (0, R(30), 0))
        elif style == 'bun':
            put(rbox(nm + '_hcap', (Hd * 1.08, Hd * 1.02, Hd * 0.34), hm, 0.45), h, (0, Hd * 0.02, Hd * 0.4))
            put(rbox(nm + '_hback', (Hd * 1.06, Hd * 0.34, Hd * 0.8), hm, 0.45), h, (0, Hd * 0.34, Hd * 0.05))
            put(hz.sphere(nm + '_bun', (0, 0, 0), Hd * 0.22, hm), h, (0, Hd * 0.42, Hd * 0.48))
            put(rbox(nm + '_fringe', (Hd * 0.6, Hd * 0.16, Hd * 0.2), hm, 0.48), h, (Hd * 0.18, -Hd * 0.42, Hd * 0.42), (R(-10), R(18), 0))
            for sx in (-1, 1):
                put(rbox(nm + '_side%d' % sx, (Hd * 0.14, Hd * 0.6, Hd * 0.62), hm, 0.45), h, (sx * Hd * 0.52, Hd * 0.06, Hd * 0.1))
        elif style == 'short':
            put(rbox(nm + '_hcap', (Hd * 1.06, Hd * 0.98, Hd * 0.26), hm, 0.45), h, (0, Hd * 0.03, Hd * 0.43))
            put(rbox(nm + '_hback', (Hd * 1.05, Hd * 0.26, Hd * 0.5), hm, 0.45), h, (0, Hd * 0.37, Hd * 0.18))
            put(rbox(nm + '_quiff', (Hd * 0.7, Hd * 0.3, Hd * 0.2), hm, 0.48), h, (-Hd * 0.08, -Hd * 0.3, Hd * 0.5), (R(-20), R(-8), 0))
        elif style == 'bald_ring':
            for sx in (-1, 1):
                put(rbox(nm + '_ring%d' % sx, (Hd * 0.14, Hd * 0.7, Hd * 0.3), hm, 0.45), h, (sx * Hd * 0.52, Hd * 0.12, Hd * 0.05))
            put(rbox(nm + '_ringb', (Hd * 0.9, Hd * 0.14, Hd * 0.3), hm, 0.45), h, (0, Hd * 0.47, Hd * 0.05))
            put(rbox(nm + '_tash', (Hd * 0.42, Hd * 0.12, Hd * 0.09), hm, 0.48), h, (0, -Hd * 0.5, -Hd * 0.12))

    # ------------------------------------------------------------ animation
    def face(self, t, expr):
        i = EXPR.index(expr)
        col, row = i % 4, i // 4
        mp = self.face_map.inputs['Location']
        mp.default_value = (col * 0.25, (3 - row) * 0.25, 0)
        mp.keyframe_insert('default_value', frame=T(t))
        hz._const(self.face_nt.animation_data)

    def blink(self, t, back='neutral'):
        self.face(t, 'blink')
        self.face(t + 0.1, back)

    def talk(self, t0, t1, rest='neutral', a='talk_a', o='talk_o'):
        t, i = t0, 0
        while t < t1 - 0.06:
            self.face(t, (a, o, rest, a)[i % 4])
            t += 0.1 + 0.03 * (i % 3)
            i += 1
        self.face(t1, rest)

    def pose(self, t, interp='BEZIER', **J):
        """J: joint=(x,y,z) degrees. joints: neck, pelvis, hipL/R, kneeL/R, shoL/R, elbL/R, wristL/R"""
        for j, v in J.items():
            o = self.joint(j)
            hz.key(o, 'rotation_euler', T(t), Vector([R(a) for a in v]), interp)

    def joint(self, j):
        if j in ('neck', 'pelvis', 'root'):
            return getattr(self, j)
        part, side = j[:-1], j[-1]
        return {'hip': self.hip, 'knee': self.knee, 'sho': self.sho, 'elb': self.elb, 'wrist': self.hand}[part][side]

    def reach(self, t, side, target, bend=35, interp='BEZIER', wrist=(0, 0, 0)):
        """2-bone arm IK: put the hand (palm centre) of arm <side> at world point <target> at time t.
        bend = minimum elbow bend (deg); the chord compensation keeps the hand on target."""
        f = T(t)
        # pelvis matrix in the root's parent space, evaluated from the f-curves (no depsgraph update: fast)
        Mr = Matrix.LocRotScale(_ev(self.root, 'location', f), Euler(_ev(self.root, 'rotation_euler', f)), _ev(self.root, 'scale', f))
        Mp = Matrix.LocRotScale(_ev(self.pelvis, 'location', f), Euler(_ev(self.pelvis, 'rotation_euler', f)), _ev(self.pelvis, 'scale', f))
        p = (Mr @ Mp).inverted() @ Vector(target)     # target is in the root's parent (set) space
        sh = self.sho[side].location
        v = p - sh
        d = v.length
        l1, l2 = self.arm_l
        d = max(abs(l1 - l2) + 1e-3, min(d, (l1 + l2) * 0.999))
        # elbow interior angle from the law of cosines -> bend beta (0 = straight)
        cosE = (l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2)
        beta = math.pi - math.acos(max(-1, min(1, cosE)))
        beta = max(beta, R(bend)) if d < (l1 + l2) * 0.98 else beta
        alpha = math.atan2(l2 * math.sin(beta), l1 + l2 * math.cos(beta))
        u = v.normalized()
        th = math.asin(max(-1, min(1, u.y)))
        ph = math.atan2(-u.x, -u.z)
        self.pose(t, interp, **{'sho' + side: (math.degrees(th + alpha), math.degrees(ph), 0),
                                'elb' + side: (-math.degrees(beta), 0, 0), 'wrist' + side: wrist})

    def rest(self, t, interp='BEZIER'):
        self.pose(t, interp, neck=(0, 0, 0), pelvis=(0, 0, 0), hipL=(0, 0, 0), hipR=(0, 0, 0), kneeL=(0, 0, 0), kneeR=(0, 0, 0),
                  shoL=(0, 0, -4), shoR=(0, 0, 4), elbL=(8, 0, 0), elbR=(8, 0, 0))

    def place(self, t, loc=None, rot_z=None, interp='CONSTANT'):
        if loc is not None:
            hz.key(self.root, 'location', T(t), Vector(loc), interp)
        if rot_z is not None:
            hz.key(self.root, 'rotation_euler', T(t), Vector((0, 0, rot_z)), interp)

    def walk(self, t0, t1, p0, p1, step=0.36, swing=26, run=False):
        """planted-ish walk: root slides linearly, legs/arms swing, pelvis bobs twice per cycle"""
        rz = math.atan2(p1[0] - p0[0], -(p1[1] - p0[1]))
        self.place(t0, p0, rz, 'LINEAR')
        self.place(t1, p1, None, 'LINEAR')
        n = max(2, int(round((t1 - t0) / step)))
        dt = (t1 - t0) / n
        sw = swing * (1.5 if run else 1.0)
        L = self.d['leg']
        for i in range(n + 1):
            t = t0 + i * dt
            a = 0 if i in (0, n) else (sw if i % 2 else -sw)
            self.pose(t, hipL=(a, 0, 0), hipR=(-a, 0, 0), shoL=(-a * 0.9, 0, -4), shoR=(a * 0.9, 0, 4),
                      elbL=(18 + (abs(a) * 0.4 if run else 0), 0, 0), elbR=(18, 0, 0), kneeL=(0, 0, 0), kneeR=(0, 0, 0),
                      pelvis=(6 if run else 2, 0, (a * 0.12)))
            if 0 < i < n:   # passing position: the back leg's knee bends
                tm = t + dt / 2
                self.pose(tm, kneeL=(-38 if i % 2 == 0 else -6, 0, 0), kneeR=(-6 if i % 2 == 0 else -38, 0, 0))
            hz.key(self.pelvis, 'location', T(t), Vector((0, 0, L)), 'BEZIER')
            if i < n:
                hz.key(self.pelvis, 'location', T(t + dt / 2), Vector((0, 0, L + 0.035 * (1.6 if run else 1))), 'BEZIER')

    def breathe(self, t0, t1, amt=0.012, period=2.6):
        t, i = t0, 0
        while t <= t1:
            hz.key(self.torso, 'scale', T(t), Vector((1, 1, 1 + (amt if i % 2 else 0))), 'BEZIER')
            t += period / 2
            i += 1

    def look(self, t, yaw=0, pitch=0, roll=0, dur=0.25):
        o = self.neck
        hz.key(o, 'rotation_euler', T(t), o.rotation_euler.copy(), 'BEZIER')
        hz.key(o, 'rotation_euler', T(t + dur), Vector((R(pitch), R(roll), R(yaw))), 'BEZIER')


def guest(name, loc=(0, 0, 0), rot_z=0.0, height=2.6):
    """THE GUEST: the series' recurring entity. Realistic, detailed, wrong. Too tall, too thin, a tailored
    charcoal suit, long pale hands with long fingers, and a smooth face with only the faint memory of features."""
    s = height / 2.6
    g = Folk.__new__(Folk)
    g.name, g.d = name, dict(leg=1.25 * s, torso=0.82 * s, head=0.3 * s, w=0.42 * s)
    L, Tr, W = g.d['leg'], g.d['torso'], g.d['w']
    g.root = empty(name, None, loc)
    g.root.rotation_euler = (0, 0, rot_z)
    suit = fabric(name + '_suit', (0.025, 0.026, 0.03), rough=0.7, scale=600, bump=0.2, sheen=0.6)
    shirt = fabric(name + '_shirt', (0.55, 0.55, 0.52), scale=500)
    skin = hz.mat_plaster(name + '_skin', (0.58, 0.56, 0.54), 0.5, 0.2, 30)
    hz._bsdf(skin).inputs['Subsurface Weight'].default_value = 0.3
    shoe = hz.mat(name + '_shoe', (0.01, 0.01, 0.01), 0.25, coat=0.8)
    g.mats = dict(top=suit, skin=skin)
    g.face = lambda *a, **k: None
    g.pelvis = empty(name + '_pelvis', g.root, (0, 0, L))
    g.torso = put(rbox(name + '_torso', (W, W * 0.5, Tr), suit, 0.2), g.pelvis, (0, 0, Tr / 2))
    put(rbox(name + '_shirtv', (W * 0.22, 0.02, Tr * 0.4), shirt, 0.2), g.pelvis, (0, -W * 0.255, Tr * 0.78))
    put(rbox(name + '_tie', (W * 0.07, 0.02, Tr * 0.42), hz.mat(name + '_tiem', (0.05, 0.005, 0.008), 0.4), 0.2), g.pelvis, (0, -W * 0.27, Tr * 0.72))
    for sx in (-1, 1):
        put(rbox(name + '_lapel%d' % sx, (W * 0.16, 0.025, Tr * 0.45), suit, 0.2), g.pelvis, (sx * W * 0.15, -W * 0.255, Tr * 0.75), (0, R(sx * 14), 0))
    g.hip, g.knee, g.sho, g.elb, g.hand = {}, {}, {}, {}, {}
    lw = W * 0.32
    for sd, x in (('L', -W * 0.25), ('R', W * 0.25)):
        h = empty(name + '_hip' + sd, g.pelvis, (x, 0, 0)); g.hip[sd] = h
        put(rbox(name + '_thigh' + sd, (lw, lw, L * 0.52), suit, 0.3), h, (0, 0, -L * 0.25))
        k = empty(name + '_knee' + sd, h, (0, 0, -L * 0.5)); g.knee[sd] = k
        put(rbox(name + '_shin' + sd, (lw * 0.9, lw * 0.9, L * 0.5), suit, 0.3), k, (0, 0, -L * 0.24))
        put(rbox(name + '_shoe' + sd, (lw * 1.0, lw * 2.0, 0.07 * s), shoe, 0.4), k, (0, -lw * 0.4, -L * 0.48))
    aw = W * 0.2
    for sd, x in (('L', -(W / 2 + aw / 2)), ('R', W / 2 + aw / 2)):
        sh = empty(name + '_sho' + sd, g.pelvis, (x, 0, Tr - aw * 0.5)); g.sho[sd] = sh
        put(rbox(name + '_uarm' + sd, (aw, aw, Tr * 0.72), suit, 0.3), sh, (0, 0, -Tr * 0.34))
        e = empty(name + '_elb' + sd, sh, (0, 0, -Tr * 0.7)); g.elb[sd] = e
        put(rbox(name + '_farm' + sd, (aw * 0.9, aw * 0.9, Tr * 0.68), suit, 0.3), e, (0, 0, -Tr * 0.32))
        wr = empty(name + '_wrist' + sd, e, (0, 0, -Tr * 0.68)); g.hand[sd] = wr
        g.arm_l = (Tr * 0.7, Tr * 0.68 + aw * 1.2)
        put(rbox(name + '_palm' + sd, (aw * 0.75, aw * 0.38, aw * 1.0), skin, 0.35), wr, (0, 0, -aw * 0.45))
        for fi in range(4):      # long fingers, slightly curled
            fx = (fi - 1.5) * aw * 0.17
            f1 = put(hz.cyl(name + '_f%d%s' % (fi, sd), (0, 0, 0), aw * 0.065, aw * 0.75, skin, 10), wr, (fx, -0.005, -aw * 1.25))
            f2 = put(hz.cyl(name + '_g%d%s' % (fi, sd), (0, 0, 0), aw * 0.055, aw * 0.55, skin, 10), wr, (fx, -aw * 0.08, -aw * 1.85), (R(-14), 0, 0))
    g.neck = empty(name + '_neck', g.pelvis, (0, 0, Tr))
    put(hz.cyl(name + '_neckc', (0, 0, 0), 0.05 * s, 0.22 * s, skin, 16), g.neck, (0, 0, 0.09 * s))
    put(hz.cyl(name + '_collar', (0, 0, 0), 0.065 * s, 0.06 * s, shirt, 20), g.neck, (0, 0, 0.0))
    hd = hz.uncanny_head(name + '_head', (0, 0, 0), 0.15 * s, skin, smile=0.0, sockets=0.42, elong=1.22)
    g.head = put(hd, g.neck, (0, 0, 0.3 * s))
    return g


def contact_shadow_floor(name, size=(40, 40)):
    pass
