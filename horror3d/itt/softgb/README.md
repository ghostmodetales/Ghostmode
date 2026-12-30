# Character models v5: SoftGB R6 body + our own hair, faces and clothes (owner brief 2026-12-30)

Status: three turnaround sheets delivered for approval. No video yet, and the lighting is unchanged (approved Test B daylight).

## Audit of the previous model (`lib/r6.py`)
- 100 % procedural: every mesh was built with bmesh in our own code, and nothing was imported (no .blend/.glb/.fbx, no libraries).
- The only images were our own painted textures: `kid_torso/arm/leg.png` and the face atlas.
- Measured proportions already matched R6 (torso 2×2×1, limbs 1×2×1, head ⌀1.24 × 1.22 studs).
- What read as "not a real avatar":
  - the moulded hair: 9,360 polys of smooth bezier locks
  - the anime-style face (irises, lids, blush)
  - glossy skin
  - the large Boo plush on the chest

## What is used now
| Part | Source | Licence | Imported or generated |
|---|---|---|---|
| R6 body + armature (head, torso, arms, legs, IK, head bone) | SoftGB "Roblox Starter Rigs" v1.2, `Starter_Blocky_Rig.blend`, $0 Gumroad checkout by the owner | personal + commercial use allowed; **redistribution prohibited** (even modified) | **imported** at build time from `SOFTGB_DIR` (outside this public repo; never committed or uploaded) |
| Clothing texture | `paint.py`: our own designs (GhostModeTales hoodie with a small Boo print, cords and pocket; mom's cardigan; Mr. Pell's waistcoat, tie and shirt), baked into the rig's UV layout by 3D position | ours | generated |
| Face decals | `paint.py`: our own classic-style decals (solid black oval eyes + catchlight, short brows, thin mouths; lashes, lips, glasses, moustache per character), 6 expressions each | ours | generated |
| Hair | `lib/gamehair.py`: our own faceted low-poly game hair (prism locks, flat shading, 3 tones; bob + clip, bun + face-framing curtains, ring + bald crown) | ours | generated |
| Materials | the rig's single material, re-pointed at our textures; matte plastic (roughness 0.58, specular 0.32, no coat/subsurface) | n/a | adjusted |

**Not used from the pack:**
- the Blender add-on script (not installed and not run)
- the 382 "Roblox HD Faces": recreations of platform-owned catalogue faces; SoftGB's licence cannot clear those rights
- the Man/Woman/Boy/Girl/2.0/Superhero rigs: they are not classic R6

**Hair:** no free hair asset with a verifiable commercial licence in this style was found.
- Quaternius (CC0) serves its downloads through Google Drive, which this environment cannot reach.
- The OpenGameArt and CGTrader items found are not this style, or each carries its own licence.
- So the hair is original geometry.

## How to run
1. `python dump_uv.py -- <Starter_Blocky_Rig.blend> uvw.json` (bpy): the rest-pose geometry dump.
2. `python3 paint.py uvw.json <texdir>`: textures for kid, mom and pell.
3. `SOFTGB_DIR=<rigs dir> SG_TEX=<texdir> python turnaround.py -- --chars kid,mom,pell --out out`: 9 stills at 1080×1920.

## Before any farm render
The public render farm cannot download the rig from this repo. Any later video job will need a private fetch, for example:
- a private repo, or
- the owner's Gumroad link stored as an Actions secret.

The rig must never be placed in a release or a workflow artifact.
