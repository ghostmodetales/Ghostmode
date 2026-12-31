"""Clean Roblox-style game materials (2026-12-31): our own generated tiling textures + world-scale box UVs.
Replaces baked procedural noise (blotchy wallpaper, stretched grain) on walls, floors, roofs, paths and grass.
Each category is a 512 px tile, tinted by the surface's own average colour, so sets keep their palette."""
import os, math
import numpy as np
import bpy, bmesh

# keyword in material name -> (category, tile size in metres)
RULES = [('brick', ('brick', 1.2)), ('siding', ('siding', 1.2)), ('shing', ('shingle', 1.4)), ('deckW', ('planks', 1.2)),
         ('ktop', ('planks', 1.0)), ('ktw', ('planks', 1.2)), ('floor', ('planks', 1.2)), ('kwp', ('paint', 2.0)),
         ('wallp', ('paint', 2.0)), ('bwall', ('paint', 2.0)), ('plaster', ('paint', 2.0)), ('swalk', ('slabs', 1.5)),
         ('curb', ('slabs', 1.0)), ('fnd', ('slabs', 1.2)), ('asph', ('asphalt', 3.0)), ('verg', ('grass', 2.0)),
         ('lawn', ('grass', 2.0)), ('grass', ('grass', 2.0)),
         # v8 (owner brief 2027-01-01): roads, trees, roofs, paths, porches
         ('road', ('asphalt', 3.0)), ('gtbark', ('bark', 0.8)), ('bark', ('bark', 0.8)), ('trunk', ('bark', 0.8)), ('trk', ('bark', 0.8)),
         ('gtleaf', ('leaves', 1.2)), ('leaf', ('leaves', 1.2)), ('canopy', ('leaves', 1.2)), ('fol', ('leaves', 1.2)),
         ('roof', ('shingle', 1.4)), ('pave', ('slabs', 1.5)), ('path', ('slabs', 1.2)), ('porch', ('planks', 1.2))]
N = 512
CC0 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'cc0')
# v8: photo-detail only (no drawn pattern) for organic surfaces; fixed palettes where the old procedural colour was wrong
PHOTO_ONLY = {'brick', 'shingle', 'grass', 'asphalt', 'leaves', 'bark'}
PALETTE = {'asphalt': (0.36, 0.37, 0.40), 'slabs': (0.74, 0.73, 0.70), 'bark': (0.42, 0.29, 0.19)}   # EP05 roads were near-black
MIN_LUM = {'grass': .28, 'leaves': .26, 'shingle': .22, 'brick': .25, 'planks': .22, 'siding': .3, 'paint': .3}
STRENGTH = {'asphalt': 0.55, 'slabs': 0.35, 'grass': 0.5, 'brick': 0.6, 'siding': 0.25, 'shingle': 0.55, 'planks': 0.45,
            'floor': 0.35, 'paint': 0.12, 'bark': 0.7, 'leaves': 0.6}
_DET = {}


def detail(cat):
    """CC0 photo detail (assets/cc0/<cat>.png) as a luminance multiplier around 1.0; flat if missing"""
    if cat not in _DET:
        f = os.path.join(CC0, cat + '.png')
        if os.path.exists(f):
            from PIL import Image
            a = np.asarray(Image.open(f).convert('L').resize((N, N)), np.float32) / 128.0
            _DET[cat] = 1 + (a - a.mean()) * STRENGTH.get(cat, 0.4)
        else:
            _DET[cat] = np.ones((N, N), np.float32)
    return _DET[cat]


def palette(cat, col):
    col = PALETTE.get(cat, col)
    lum = 0.2126 * col[0] + 0.7152 * col[1] + 0.0722 * col[2]
    lo = MIN_LUM.get(cat, 0)
    if lum < lo and lum > 1e-4:
        col = tuple(min(1, c * lo / lum) for c in col)
    return col


def category(mat_name):
    for k, v in RULES:
        if k.lower() in mat_name.lower():
            return v
    return None


def _noise(seed, s=N, blur=1):
    r = np.random.default_rng(seed).standard_normal((s, s))
    for _ in range(blur):
        r = (r + np.roll(r, 1, 0) + np.roll(r, -1, 0) + np.roll(r, 1, 1) + np.roll(r, -1, 1)) / 5
    return r / (r.std() + 1e-6)


def pattern(cat):
    """luminance multiplier map (N x N), around 1.0; seamless"""
    y, x = np.mgrid[0:N, 0:N] / N
    rng = np.random.default_rng(7)
    if cat == 'planks':
        rows = 6; ri = np.floor(y * rows).astype(int)
        var = rng.uniform(0.9, 1.08, rows)[ri]
        grain = 1 + 0.035 * np.sin((x * 40 + ri * 3.1) * math.pi + 2 * _noise(1, blur=3))
        seam = np.where((y * rows) % 1 < 0.035, 0.72, 1.0)
        off = (ri % 2) * 0.5
        endj = np.where(((x + off) * 2) % 1 < 0.012, 0.78, 1.0)
        return var * grain * seam * endj
    if cat == 'brick':
        rows = 8; ri = np.floor(y * rows).astype(int); off = (ri % 2) * 0.5
        cols = 4; ci = np.floor((x + off / cols) * cols).astype(int) % cols
        var = rng.uniform(0.88, 1.1, (rows, cols))[ri, ci]
        mort = ((y * rows) % 1 < 0.09) | (((x + off / cols) * cols) % 1 < 0.045)
        return np.where(mort, 1.45, var * (1 + 0.03 * _noise(2, blur=2)))
    if cat == 'siding':
        rows = 6; f = (y * rows) % 1
        return 0.86 + 0.16 * f + np.where(f < 0.05, -0.18, 0) + 0.01 * _noise(3, blur=3)
    if cat == 'shingle':
        rows = 7; ri = np.floor(y * rows).astype(int); off = (ri % 2) * 0.5
        ci = np.floor((x + off / 5) * 5).astype(int) % 5
        var = rng.uniform(0.85, 1.1, (rows, 5))[ri, ci]
        f = (y * rows) % 1
        return var * (0.82 + 0.22 * f) * np.where(((x + off / 5) * 5) % 1 < 0.03, 0.75, 1.0)
    if cat == 'slabs':
        seam = ((y % 1) < 0.02) | ((x % 1) < 0.02)
        return np.where(seam, 0.8, 1.0 + 0.025 * _noise(4, blur=2))
    if cat == 'asphalt':
        return 1.0 + 0.05 * _noise(5, blur=1)
    if cat in ('bark', 'leaves'):
        return np.ones((N, N))
    if cat == 'grass':
        return 1.0 + 0.06 * _noise(6, blur=1) + 0.04 * _noise(16, blur=6)
    return 1.0 + 0.012 * _noise(8, blur=4)                 # paint: smooth, a hint of texture


def texture(cat, col, outdir):
    """col = average sRGB 0..1 of the surface; returns a bpy image (saved PNG)"""
    os.makedirs(outdir, exist_ok=True)
    col = palette(cat, col)
    key = 'v2%s_%02x%02x%02x' % ((cat,) + tuple(int(max(0, min(1, c)) * 255) for c in col))
    path = os.path.join(outdir, key + '.png')
    if key in bpy.data.images:
        return bpy.data.images[key]
    det = detail(cat)
    lum = (det if cat in PHOTO_ONLY else pattern(cat) * det)[..., None]
    rgb = np.clip(np.array(col)[None, None, :] * lum, 0, 1)
    px = np.concatenate([rgb, np.ones((N, N, 1))], 2)[::-1].astype(np.float32).ravel()
    im = bpy.data.images.new(key, N, N)
    im.pixels.foreach_set(px); im.filepath_raw = path; im.file_format = 'PNG'; im.save()
    return im


def box_uv(o, tile):
    """world-scale box projection into UV layer 'rbx' (u along the horizontal, v up on walls)"""
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me)
    uvl = bm.loops.layers.uv.get('rbx') or bm.loops.layers.uv.new('rbx')
    mw = o.matrix_world; rot = mw.to_3x3().normalized()
    for f in bm.faces:
        n = rot @ f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for lp in f.loops:
            p = mw @ lp.vert.co
            if ax == 2:
                u, v = p.x, p.y
            elif ax == 0:
                u, v = p.y, p.z
            else:
                u, v = p.x, p.z
            lp[uvl].uv = (u / tile, v / tile)
    bm.to_mesh(me); bm.free()


def material(src_name, cat, img):
    m = bpy.data.materials.new('rbx_' + src_name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.7
    tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = img; tn.interpolation = 'Cubic'
    uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'rbx'
    nt.links.new(uv.outputs['UV'], tn.inputs['Vector']); nt.links.new(tn.outputs['Color'], b.inputs['Base Color'])
    return m
