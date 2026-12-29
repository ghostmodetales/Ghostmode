"""'Every year, he's closer' (psychological horror): the yearly photos of our house.
Same street angle every year, different season. The Visitor (tall, faceless) is a little closer each year.
Photo 5 is taken from INSIDE, looking down at Dad on the lawn.
Run: python photos.py -- --spp 40   ->  ../hallway/assets/photo_N_raw.png ; then python age.py"""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
import bpy
import hz

o = hz.cli()
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hallway', 'assets'))
os.makedirs(OUT, exist_ok=True)
SPP = o['spp'] or 40
ONLY = set((o.get('only') or '1,2,3,4,5').split(','))


def siding(name, color):
    """horizontal clapboard siding: stripes + bump + weathering"""
    m = hz.mat(name, color, 0.75)
    n, l = m.node_tree.nodes, m.node_tree.links
    tc = n.new('ShaderNodeTexCoord')
    wv = n.new('ShaderNodeTexWave')
    wv.wave_type = 'BANDS'
    wv.bands_direction = 'Z'
    wv.wave_profile = 'SAW'
    wv.inputs['Scale'].default_value = 4.2
    l.new(tc.outputs['Object'], wv.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 3
    nz.inputs['Detail'].default_value = 8
    l.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = hz._ramp(m, nz.outputs['Fac'], [(0.35, tuple(x * 0.62 for x in color)), (0.7, color)])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 0.35
    l.new(cr, mx.inputs['A']); l.new(wv.outputs['Color'], mx.inputs['B'])
    l.new(mx.outputs['Result'], hz._bsdf(m).inputs['Base Color'])
    hz._bump(m, wv.outputs['Fac'], 0.6, 0.01)
    return m


def shingles(name, color):
    m = hz.mat(name, color, 0.85)
    n, l = m.node_tree.nodes, m.node_tree.links
    tc = n.new('ShaderNodeTexCoord')
    br = n.new('ShaderNodeTexBrick')
    br.inputs['Scale'].default_value = 3.0
    br.inputs['Row Height'].default_value = 0.3
    br.inputs['Brick Width'].default_value = 0.6
    br.inputs['Color1'].default_value = tuple(color) + (1,)
    br.inputs['Color2'].default_value = tuple(x * 0.7 for x in color) + (1,)
    br.inputs['Mortar'].default_value = (0.01, 0.01, 0.01, 1)
    br.inputs['Mortar Size'].default_value = 0.01
    l.new(tc.outputs['Object'], br.inputs['Vector'])
    l.new(br.outputs['Color'], hz._bsdf(m).inputs['Base Color'])
    hz._bump(m, br.outputs['Fac'], 0.5, 0.02)
    return m


def house(night=False, lit=('L', 'R', 'D'), snow=False, door_open=False):
    """two-storey clapboard house at y=10 (front face y=7), porch, gable roof, chimney"""
    wall = siding('siding', (0.62, 0.62, 0.58) if not night else (0.5, 0.52, 0.52))
    trim = hz.mat('trim', (0.86, 0.85, 0.8), 0.55)
    hb = hz.cube('house', (0, 10, 3.0), (10, 6, 6.0), wall)
    for k_, (x_, z_) in {'L': (-2.8, 4.4), 'R': (2.8, 4.4), 'DL': (-2.8, 1.6), 'DR': (2.8, 1.6)}.items():   # real openings
        cut = hz.cube('cut' + k_, (x_, 7.4, z_), (1.3, 1.0, 1.55))
        bo = hb.modifiers.new('b' + k_, 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut; bo.solver = 'EXACT'
        cut.hide_render = True; cut.hide_viewport = True
    # gable roof (two slabs)
    rm = shingles('shing', (0.14, 0.1, 0.09) if not snow else (0.85, 0.87, 0.9))
    for sgn in (-1, 1):
        hz.cube('roof%d' % sgn, (0, 10 + sgn * 1.6, 7.0), (10.8, 3.9, 0.22), rm, rot=(sgn * math.radians(38), 0, 0))
    gable = hz.cube('gable', (0, 7.02, 6.9), (6.0, 0.1, 2.0), wall)
    hz.cube('chimney', (3.0, 10.5, 8.0), (0.8, 0.8, 2.8), hz.mat_plaster('brick', (0.3, 0.12, 0.08), 0.9, 0.5, 6))
    glass = hz.mat_glass('wglass', (0.85, 0.88, 0.9), 0.04)
    glow = hz.mat_emit('wglow', (1.0, 0.62, 0.3), 3.2)
    curtain = hz.mat('curtain', (0.75, 0.62, 0.45), 0.9, transmission=0.0, emit=(1.0, 0.6, 0.3), emit_str=0.9 if night else 0.0)
    wins = {'L': (-2.8, 4.4), 'R': (2.8, 4.4), 'DL': (-2.8, 1.6), 'DR': (2.8, 1.6)}
    for k, (x, z) in wins.items():
        for bx, bz, bw, bh in ((x, z + 0.82, 1.5, 0.12), (x, z - 0.82, 1.6, 0.14), (x - 0.7, z, 0.12, 1.75), (x + 0.7, z, 0.12, 1.75)):
            hz.cube('wtrim%s%g%g' % (k, bx, bz), (bx, 6.94, bz), (bw, 0.1, bh), trim)
        on = night and (k in lit or (k[0] == 'D' and 'D' in lit))
        hz.cube('wpane' + k, (x, 6.93, z), (1.25, 0.04, 1.5), glass)
        back = hz.cube('wback' + k, (x, 7.86, z), (1.3, 0.05, 1.55), glow if on else hz.mat('wdark' + k, (0.01, 0.01, 0.012), 1))
        for sx in (-1, 1):   # half-drawn curtains
            hz.cube('cur%s%d' % (k, sx), (x + sx * 0.52, 7.02, z), (0.24, 0.03, 1.45), curtain)
        hz.cube('mull' + k, (x, 6.9, z), (0.05, 0.03, 1.5), trim)
        hz.cube('mullh' + k, (x, 6.9, z), (1.25, 0.03, 0.05), trim)
        if on:
            hz.light('AREA', 'wl' + k, (x, 7.7, z), 25, (1, 0.6, 0.3), 1.2, rot=(math.radians(90), 0, 0))
    # porch: deck, steps, posts, roof
    hz.cube('deck', (0, 6.0, 0.35), (5.0, 2.2, 0.3), hz.mat_wood('deckW', (0.3, 0.26, 0.22), (0.12, 0.1, 0.08), plank=2.5))
    for i in range(3):
        hz.cube('step%d' % i, (0, 4.75 - i * 0.28, 0.25 - i * 0.1), (1.6, 0.3, 0.12), trim)
    for px in (-2.3, -0.9, 0.9, 2.3):
        hz.cube('post%g' % px, (px, 5.05, 1.6), (0.14, 0.14, 2.6), trim)
    hz.cube('proof', (0, 5.9, 3.0), (5.4, 2.5, 0.16), rm, rot=(math.radians(-8), 0, 0))
    hz.cube('rail', (-1.6, 5.0, 0.9), (1.4, 0.06, 0.06), trim)
    hz.cube('rail2', (1.6, 5.0, 0.9), (1.4, 0.06, 0.06), trim)
    door_m = hz.mat('door', (0.28, 0.05, 0.04), 0.45, coat=0.4)
    d = hz.cube('door', (0, 6.95, 1.55), (1.0, 0.08, 2.1), door_m)
    if door_open:
        d.location.x -= 0.42; d.rotation_euler.z = math.radians(-70)
        hz.cube('doorvoid', (0, 7.1, 1.55), (1.0, 0.1, 2.1), hz.mat('dv', (0.001, 0.001, 0.0015), 1))
    hz.cube('dtrim', (0, 6.97, 1.6), (1.25, 0.06, 2.3), trim)
    if night:
        hz.light('POINT', 'porchlamp', (0.85, 6.7, 2.55), 18 if 'P' in lit else 0, (1, 0.7, 0.35), 0.05)
        hz.sphere('porchbulb', (0.85, 6.85, 2.55), 0.06, hz.mat_emit('pb', (1, 0.75, 0.4), 30 if 'P' in lit else 0))


def ground(color=(0.1, 0.16, 0.05), snow=False):
    m = hz.mat_plaster('lawn', (0.88, 0.9, 0.95) if snow else color, 0.95, 0.35, 18)
    hz.plane('lawn', (0, 0, 0), (120, 120), m)
    hz.cube('walk', (0, 2.4, 0.01), (1.3, 4.4, 0.02), hz.mat_plaster('walkM', (0.45, 0.44, 0.42), 0.9, 0.5, 8))
    hz.cube('street', (0, -4.5, 0.005), (80, 6, 0.01), hz.mat_plaster('asph', (0.06, 0.06, 0.065), 0.8, 0.3, 12))


def trees(season='summer', seed=4):
    rng = random.Random(seed)
    leaf = {'summer': (0.05, 0.12, 0.03), 'autumn': (0.45, 0.16, 0.03), 'winter': None, 'spring': (0.1, 0.18, 0.05)}[season]
    bark = hz.mat('bark', (0.07, 0.05, 0.04), 0.9)
    lm = hz.mat_plaster('leafM', leaf, 0.85, 0.6, 9) if leaf else None
    for i, (x, y) in enumerate(((-8.5, 9), (8.6, 8), (-12, 14), (12.5, 13), (-6.5, 16), (7, 17), (-16, 6), (16, 5))):
        h = 7 + rng.random() * 3
        t = hz.cyl('trunk%d' % i, (x, y, h / 2), 0.25, h, bark, 12)
        for b in range(4):    # branches
            a = rng.random() * 6.28
            hz.cyl('br%d_%d' % (i, b), (x + math.cos(a) * 0.7, y + math.sin(a) * 0.7, h * (0.55 + b * 0.1)), 0.06, 2.0, bark, 6,
                   rot=(math.cos(a) * 0.9, math.sin(a) * 0.9, 0))
        if lm:
            for j in range(5):
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.6 + rng.random(),
                                                      location=(x + (rng.random() - .5) * 2.4, y + (rng.random() - .5) * 2.4, h - 0.6 + rng.random() * 1.6))
                f = bpy.context.object
                f.name = 'fol%d_%d' % (i, j)
                dm = f.modifiers.new('d', 'DISPLACE')
                tex = bpy.data.textures.new('ft%d_%d' % (i, j), 'CLOUDS'); tex.noise_scale = 0.6
                dm.texture = tex; dm.strength = 0.7
                f.data.materials.append(lm)
                bpy.ops.object.shade_smooth()


def fence():
    pm = hz.mat('picket', (0.82, 0.82, 0.78), 0.6)
    for i in range(-22, 23):
        if abs(i) < 2:
            continue
        hz.cube('pk%d' % i, (i * 0.36, -0.6, 0.5), (0.1, 0.04, 1.0), pm)
    hz.cube('fr1', (0, -0.62, 0.75), (16, 0.04, 0.07), pm)


def streetlight(x=-5.5, y=-1.6, on=True):
    pole = hz.mat('pole', (0.08, 0.09, 0.1), 0.4, metal=0.8)
    hz.cyl('slpole', (x, y, 2.6), 0.07, 5.2, pole, 12)
    hz.cube('slarm', (x + 0.6, y, 5.15), (1.3, 0.08, 0.08), pole)
    hz.sphere('slbulb', (x + 1.15, y, 5.0), 0.14, hz.mat_emit('slb', (1, 0.72, 0.4), 40 if on else 0), scale=(1.4, 1, 0.6))
    if on:
        l = hz.light('SPOT', 'sl', (x + 1.15, y, 4.95), 900, (1, 0.62, 0.32), rot=(0, 0, 0), spot=95, blend=0.6, shadow_soft=0.1)


def visitor(loc, rot_z=0.0, tall=1.3, h=2.35):
    v = hz.figure('visitor', loc, h, hz.mat('vcoat', (0.01, 0.01, 0.012), 0.9), hz.mat('vskin', (0.7, 0.7, 0.68), 0.4, sss=0.2),
                  build=0.78, tall=tall, m_pants=hz.mat('vpants', (0.006, 0.006, 0.008), 0.9))
    v.rotation_euler = (0, 0, rot_z)
    return v


def snowfall(seed=2):
    rng = random.Random(seed)
    sm = hz.mat_emit('snow', (0.9, 0.92, 1), 1.2)
    for i in range(220):
        hz.sphere('sn%d' % i, ((rng.random() - .5) * 14, rng.random() * 9 - 2, rng.random() * 7), 0.025 + rng.random() * 0.03, sm, seg=6)


def shoot(name, cam=(0, -6.5, 1.6), look=(0, 8, 3.2), lens=30, res=(900, 675), sun=None, world=None, flash=0.0, extra=None):
    if name.split('_')[1] not in ONLY:
        return
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    c = hz.Cam(lens)
    c.rig.location = cam
    c.target.location = look
    if world:
        hz.world_color(*world)
    if sun:
        s = hz.light('SUN', 'sun', (0, 0, 10), sun[0], sun[1], rot=sun[2])
        s.data.angle = math.radians(4)
    if flash:
        hz.light('AREA', 'flash', (cam[0] + 0.15, cam[1] + 0.3, cam[2] + 0.12), flash, (1, 0.97, 0.92), 0.25, rot=(math.radians(90), 0, 0))
    if extra:
        extra(c)
    sc.cycles.samples = SPP
    sc.render.filepath = os.path.join(OUT, name + '_raw.png')
    bpy.ops.render.render(write_still=True)


R = math.radians
# 1  summer evening: the Visitor in the upstairs LEFT window (only a pale face-shape in the glow, behind the curtain gap)
if '1' in ONLY:
    hz.new_scene(SPP, look='AgX - Base Contrast')
    ground(); trees('summer'); house(night=True, lit=('L', 'P')); fence(); streetlight(on=True)
    v = visitor((-2.75, 7.5, 3.05), 0.0, 1.0, 1.8)
    shoot('photo_1', world=((0.08, 0.1, 0.2), 1.0), sun=(0.6, (0.6, 0.65, 1.0), (R(10), 0, R(160))))
# 2  autumn dusk: on the porch, beside the post, half in shadow
if '2' in ONLY:
    hz.new_scene(SPP, look='AgX - Base Contrast')
    ground((0.16, 0.13, 0.05)); trees('autumn'); house(night=True, lit=('R', 'DL', 'P')); fence(); streetlight()
    visitor((1.75, 5.6, 0.5), R(8))
    shoot('photo_2', world=((0.22, 0.12, 0.16), 0.9), sun=(1.2, (1.0, 0.45, 0.25), (R(6), 0, R(-120))))
# 3  winter night, snow: at the front door, facing it (his back to us)
if '3' in ONLY:
    hz.new_scene(SPP, look='AgX - Base Contrast')
    ground(snow=True); trees('winter'); house(night=True, lit=('L', 'R', 'DR', 'P'), snow=True); fence(); streetlight(); snowfall()
    visitor((0.0, 6.35, 0.5), R(180))
    shoot('photo_3', world=((0.05, 0.07, 0.14), 1.0), flash=0)
# 4  spring night, rain-dark: on the lawn, halfway to the camera, facing us
if '4' in ONLY:
    hz.new_scene(SPP, look='AgX - Base Contrast')
    ground((0.07, 0.11, 0.04)); trees('spring'); house(night=True, lit=('DL',)); fence(); streetlight()
    visitor((-0.9, -1.9, 0.0), R(4))
    shoot('photo_4', world=((0.03, 0.04, 0.06), 1.0), flash=420)


# 5  taken from INSIDE: through the upstairs window glass + curtain, looking down at Dad on the lawn, camera in hand
def p5_extra(c):
    m_dad = hz.mat('dadcoat', (0.42, 0.12, 0.07), 0.85)
    dad = hz.figure('dad', (0.6, 1.4, 0), 1.8, m_dad, hz.mat('dskin', (0.58, 0.44, 0.36), 0.55, sss=0.2), build=1.05, faceless=False,
                    m_pants=hz.mat('djeans', (0.05, 0.06, 0.1), 0.85))
    hd = bpy.data.objects[dad['head']]
    hd.rotation_euler = (R(-35), 0, 0)          # looking up at the window
    c_ = hd.location
    hz.sphere('dadhair', (c_.x, c_.y + 0.03, c_.z + 0.05), 0.112, hz.mat('dhair', (0.05, 0.03, 0.02), 0.6), scale=(0.98, 1.02, 0.85)).parent = dad
    for sx in (-1, 1):
        hz.sphere('deye%d' % sx, (c_.x + sx * 0.035, c_.y - 0.098, c_.z + 0.01), 0.012, hz.mat('de', (0.02, 0.015, 0.01), 0.2)).parent = dad
    hz.cube('dcam', (0.6, 1.2, 1.32), (0.14, 0.08, 0.09), hz.mat('camb', (0.02, 0.02, 0.02), 0.3))
    # the window frame and curtain edge in the foreground (we are inside)
    trim = hz.mat('itrim', (0.75, 0.72, 0.66), 0.6)
    hz.cube('ifr_l', (-0.72, 7.25, 4.4), (0.12, 0.1, 2.0), trim)
    hz.cube('ifr_b', (0, 7.25, 3.88), (2.4, 0.12, 0.1), trim)
    hz.cube('icur', (-0.62, 7.32, 4.5), (0.5, 0.04, 2.1), hz.mat('icurM', (0.55, 0.45, 0.33), 0.9))
    # rain on the glass
    rng = random.Random(9)
    dm = hz.mat_glass('drop', (1, 1, 1), 0.0)
    for i in range(70):
        hz.sphere('drop%d' % i, ((rng.random() - .5) * 2.2, 7.15, 3.7 + rng.random() * 1.4), 0.006 + rng.random() * 0.01, dm, scale=(1, 0.4, 1.4), seg=8)
    hz.cube('ipane', (0, 7.17, 4.4), (2.3, 0.01, 2.0), hz.mat_glass('ipaneM', (0.92, 0.95, 1.0), 0.03))


if '5' in ONLY:
    hz.new_scene(SPP, look='AgX - Base Contrast')
    ground((0.07, 0.11, 0.04)); trees('spring', 6); fence(); streetlight(x=-0.6, y=-0.2)
    hz.light('SPOT', 'dadkey', (0.6, 1.8, 5.5), 600, (1, 0.7, 0.4), spot=40, blend=0.7)
    # the house's own front wall is behind the camera: we only see the outside world and Dad
    shoot('photo_5', cam=(-0.1, 7.5, 4.35), look=(0.4, 0.9, 1.1), lens=30, res=(900, 675), world=((0.05, 0.06, 0.09), 1.0), extra=p5_extra)
print('PHOTOS DONE', OUT)
