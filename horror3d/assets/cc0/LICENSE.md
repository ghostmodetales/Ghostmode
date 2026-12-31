# CC0 detail maps (Ghostmode v8, owner brief 2027-01-01)

Greyscale 512 px tiling detail maps (wrap-around high-pass, mean 128) made by `build_cc0.py` from Poly Haven
textures. Poly Haven assets are CC0 1.0 (public domain, commercial use allowed, no attribution required):
https://polyhaven.com/license (checked 2026-12-31). Only the 1K diffuse map of each source was used.

| file | Poly Haven source |
|---|---|
| asphalt.png | clean_asphalt |
| slabs.png | concrete_pavement |
| grass.png | leafy_grass |
| brick.png | brick_wall_001 |
| siding.png | white_planks_clean |
| shingle.png | grey_roof_tiles |
| planks.png | oak_wood_planks |
| floor.png | laminate_floor |
| paint.png | painted_plaster_wall |
| bark.png | bark_brown_01 |
| leaves.png | forest_leaves_02 |
| paving.png | rectangular_paving |

Rebuild: `python3 build_cc0.py <this dir> <scratch dir>` (the script sends a browser User-Agent; Python's default is refused).
