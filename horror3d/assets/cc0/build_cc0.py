import json, urllib.request, os, sys
UA = {'User-Agent': 'Mozilla/5.0 (asset fetch)'}
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA)).read()
import numpy as np
from PIL import Image, ImageFilter
SRC = {'asphalt': 'clean_asphalt', 'slabs': 'concrete_pavement', 'grass': 'leafy_grass', 'brick': 'brick_wall_001',
       'siding': 'white_planks_clean', 'shingle': 'grey_roof_tiles', 'planks': 'oak_wood_planks', 'floor': 'laminate_floor',
       'paint': 'painted_plaster_wall', 'bark': 'bark_brown_01', 'leaves': 'forest_leaves_02', 'paving': 'rectangular_paving'}
OUT = sys.argv[1]; PH = sys.argv[2]
for cat, pid in SRC.items():
    raw = os.path.join(PH, pid + '.jpg')
    if not os.path.exists(raw):
        info = json.loads(get('https://api.polyhaven.com/files/' + pid))
        open(raw, 'wb').write(get(info['Diffuse']['1k']['jpg']['url']))
    g = Image.open(raw).convert('L').resize((512, 512), Image.LANCZOS)
    a = np.asarray(g, np.float32)
    # wrap-around high-pass: keep detail, drop the photo's lighting gradient, mean 128
    big = np.tile(a, (3, 3)); lo = np.asarray(Image.fromarray(big.astype(np.uint8)).filter(ImageFilter.GaussianBlur(40)), np.float32)[512:1024, 512:1024]
    d = a - lo; d = d / (d.std() + 1e-6) * 34 + 128
    Image.fromarray(np.clip(d, 0, 255).astype(np.uint8)).save(os.path.join(OUT, cat + '.png'))
    print(cat, pid)
