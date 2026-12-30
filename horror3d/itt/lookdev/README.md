# Look test v4: A / B / C (owner brief 2026-12-30, Phase 9). Not for publishing

One scene (`scene.py`), 5 s, 151 frames, 1080×1920 at 30 fps. Lily (blue hoodie, holding Boo) walks along the sidewalk, stops and looks back over her shoulder (uneasy → dread).
The camera does one linear push-in of about 13 % with a 3° roll, as the SNX measurements describe.
Same street, same house, same character, same camera, same action. Only the look changes:

| | Character | Light / colour | Camera |
|---|---|---|---|
| **A** (current v3) | R6C (bevel 0.09: soft toy edges); expressive HD decal (coloured iris, lid shading, blush); coat + subsurface skin | dusk: lavender sky, moon 0.55, sky fill, AgX Medium High Contrast | DOF f/4 |
| **B** (game, day) | `look='game'`: bevel 0.03 (near-sharp parts); new **game decal**; matte plastic (coat 0, subsurface 0, sheen 0, roughness ≥ 0.55, bump halved) | sun 4.2 (3° disc, crisp shadows), saturated blue sky, AgX Punchy, greener lawn and trees, white picket fence | no DOF |
| **C** (game, night) | as B, plus a light-linked face key + rim (they light only her, so her face stays readable) | cool moon 1.1, bright-enough blue night sky, warm windows/streetlights, exposure +0.55 | no DOF |

## What changed in code
- `itt/r6/r6_tex.py`: new face style `'game'`.
  - Eyes: an 11-px ink rim, flat white sclera, one big black pupil and one hard catchlight.
  - Thick ink brows (W18), no blush or cheek tint, no iris colour.
  - Built with `python r6_tex.py --game kid dad`, output `assets/r6/<char>_face_game.png`.
- `lib/r6.py`: `Avatar(..., look='game')`.
  - Selects the game decal and bevel 0.03.
  - `_game_materials()` makes skin, clothing and hair matte.
  - The default `look='cinema'` leaves every existing episode unchanged.
- `itt/lookdev/scene.py` (+ `scene_A/B/C.py` wrappers for the farm).

## Compared with the public reference frames (CannonAnimates auto-frames, see the research notes)
Observed in those frames:
- Bright high-key game light, blue skies.
- Near-sharp box limbs.
- Faces as thick black line art (white eyes, black pupils, no iris colour or blush).
- Matte hair.
- Faces large in frame.

B and C move our render toward that in parts, faces and light. What is **still different** (not fixed in this test):
- Our head is still a rounded cylinder with soft caps and the hair is our own locks, not a mesh hair accessory.
- The environment is still Cycles with soft GI and textured siding, cleaner than ours in the references but not a game engine's flat shading.
- No captions, residents or audio yet: those come in the episode stage.

These are visual observations, not measured scores.

## Assets and licences checked
- **SoftGB "Roblox Starter Rigs"**: $0 on Gumroad.
  - Personal + commercial use is allowed. Redistribution, even modified, is prohibited.
  - It needs a checkout with an email (an owner action) and cannot go into this PUBLIC repo or its releases.
  - Its "Roblox HD Faces" recreate faces owned by the platform, so it is not recommended. **Not used.**
- **Quaternius UAL 1/2**: CC0, but a universal humanoid skeleton, not R6; it would need retargeting. Not used yet.
- **ambientCG**, **Poly Haven**: CC0. Not needed for this test.
- **KayKit (itch.io)**: the site returned 403, so its licence is NOT verified and it is not used.
