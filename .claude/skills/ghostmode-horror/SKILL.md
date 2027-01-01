---
name: ghostmode-horror
description: Make an "In This Town" (Ashwood) horror episode with the approved R6 blocky-avatar Blender pipeline. Covers story, the R6 rig (hair locks, face decals v2, the Guest), animation helpers, lighting, camera, QC stills, the free GitHub render farm and delivery. Use for any ITT episode, demo or shot fix.
---

# Ghostmode horror: In This Town (R6 production system)

The owner approved this R6 look as the permanent visual foundation (2026-12-29). Refine it; never replace the engine, the rig or the cast.
Cloud-only, free, iPhone-managed. Never publish before the owner approves. Never put "roblox" in captions or tags, and never use any game logo or UI: the cast is our own original R6-proportion design.

## Story (every episode)
1. **Line 1 = the rule:** "In this town, …", within 3 s. It is also the title, ≤ 6 words, built on one everyday verb or noun.
2. Demonstrate the consequence on someone else first, e.g. the neighbour and a photo.
3. Personal stake: the narrator girl (blue GhostModeTales hoodie, Boo the plush ghost) and her family.
4. Escalate through 3+ discoveries, each with a new set or shot.
5. Unpredictable twist that recontextualises line 1. The last line echoes line 1.
- Played straight: dread, no childish comedy. PG-13, psychological rather than gory.
- 90–150 s. A visual change every 1.5–3 s.
- A fresh mechanism every episode. Blocko's newest shorts fall far below its back catalogue when premises repeat (`data/itt-research.md`).

## Files
| What | Where |
|---|---|
| Rig | `horror3d/lib/r6.py`: `Avatar(name, design, loc, rz, variant='R6C', **overrides)` |
| Textures + face atlas | `horror3d/itt/r6/r6_tex.py` → `horror3d/itt/assets/r6/` (regenerate after edits: `python3 r6_tex.py kid mom …`) |
| QC sheets | `itt/r6/cast_sheet.py`, `hair_sheet.py`, `guest_sheet.py` |
| Sets | `horror3d/lib/ashwood.py` (`Set(name, offset)`, `bedroom`, `kitchen`, `photo_shop`, `house`, `yard`, …) |
| Core | `horror3d/lib/hz.py` (`new_scene`, materials, lights, `Cam`, `run`) |
| Reference episode | `horror3d/itt/ep01/` (`scene.py`, `photos.py`, `post.py`, `vo/timing.json`). Approved 10 s demo: `horror3d/itt/demo_r6/` |
| v1 (folk) backups | `scene_v1_folk.py`, `photos_v1_folk.py`, `assets/v1_folk/` (never delete) |

## R6 rig techniques that work
- **Hair = base cap + layered locks** (`hair_locks`: bezier tubes with a leaf cross-section, tapered, end caps, subsurf 1) per style:
  - `bob`: 2 side/back layers, a 9-lock side-swept fringe to the brow, crown locks.
  - `bun`, `short` (quiff), `ring` (grey tufts, bushy over the ears).
  - Material `hair_mat`: downward strand noise (mapping scale 34, 34, 2.5), never horizontal bands, which read as a helmet. Locks are ×1.12 lighter than the cap.
- **Face decals v2:** 25 expressions in a 5×5 4096 atlas (~820 px per face); `layout.json` `_face.grid/expr`.
  - Fear set (`FEAR`): panic, horrified, scream, terrified, dread, gasp, scared. Small irises with white showing all round, no blush, eye bags, forehead creases, sweat and tears.
  - Fear mouths: tall open shapes with the corners pulled DOWN. A teeth band on a wide mouth reads as a grin. Horrified = gritted teeth; confused = wavy line; `blank` = faceless twist.
  - Change faces on the word: `face(t, expr)`, `blink(t, expr)`.
- **The Guest** (`design='guest'`):
  - Scale 1.38, long arms (`arm_k=1.3`), 5 two-segment pale fingers, hat, hunch.
  - Face `extra=('guest',)`: faint sockets; `smile` = stitched too-wide grin; `scream` = black eye holes and a gaping mouth.
  - Hide him in plain sight: corners, out of focus behind her, the edge of photos. Reveal him fully only at the climax.
- **Overrides:** `Avatar(..., tex='nbr')` reuses a design with another texture set (nbr, girl87, mom87, dad87, bride, groom, fa/fm/fk, s0–s5).
- **Adults are taller:** mom 1.12, dad 1.16, pell 1.12, kid 1.0.

## Animation helpers (r6.Avatar)
- `pose(t, interp=…, **joints)`: rotations in degrees. Head: nod (+ = down), turn (+ = own left), tilt. Torso: fwd + = lean forward.
- `place(t, loc, rz)`: **CONSTANT by default** (a hold never drifts toward the next key).
- `gait(t0, t1, p0, p1, run=False)`: walk (swing 34, step 0.4 s) or run (58, 0.24 s). Torso lean + counter-twist + root bob. Turns to face the travel direction (`face_dir=True`). Route around furniture with 2 gaits.
- `reach(t, side, target)`: rigid arm aim in set-local space. `look(t, target)`.
- `tremble(t0, t1, amp)` fear shake; `recoil(t, back)` jump back.
- `hold(o, side, offset, rot)` parents a prop to the hand. `hug(o, t)` holds Boo against the chest.
- Physical interaction every scene: a hand on a shoulder, passing a print, the loupe, the Guest's hand on her shoulder.

## Light and camera
- `new_scene(spp=14, …)` + `adaptive_threshold 0.03`. This matches spp 24 within 0.3/255 mean and is ~35 % faster. AgX Punchy, exposure +0.3.
- **No excessive darkness:** night is moonlit blue with a warm practical; the kitchen morning is bright; dusk is a lit sky. Check every still on a phone-brightness contact sheet.
- **No unnecessary blur:** `stop()` clamps the f-stop to ≥ 2.8. Pass a negative f-stop (e.g. -1.8) only for a deliberate shallow-focus reveal.
- One shot per line or half-line. Never the same composition twice in a row. Mix ECU face, OTS, low angle, high angle, insert (photo/board), floor-level POV, wide.
- Camera paths must never pass through a character (heads: kid ~1.4 m, Guest ~2.15 m).

## QC loop (mandatory)
1. `cd horror3d/itt/<ep> && /home/user/bpyenv/bin/python scene.py -- --stills <60 % of every shot> --pct 25 --spp 8 --out <scratch>`. This takes ~3 min for 41 shots.
2. Build a contact sheet (7 columns) and LOOK at it. Check for dark shots, wrong framing, faces hidden by arms, characters walking through furniture, held props floating, and a friendly-looking fear face.
3. Probe positions without rendering: `runpy` the scene with `hz.run` stubbed, then `frame_set` and print `matrix_world` (see the session notes in CLAUDE.md).
4. At most 3 fix cycles, then render.

## Free render farm
- `.github/workflows/render-3d.yml` on the public repo: 20 standard runners, 340 min per job.
- Long episodes go in two runs:
  - Part A: `start=1 end=N/2 post= tag=<ep>a`. Publishes `picture.mp4`, near-lossless.
  - Part B: `start=N/2+1 end=N join=<partA release tag> post=horror3d/itt/<ep>/post.py tag=<ep>`. Prepends part A, then runs post (mix, captions, grade, loudnorm).
- Dispatch with REST: `gh api -X POST repos/ghostmodetales/Ghostmode/actions/workflows/render-3d.yml/dispatches -f ref=main -f 'inputs[script]=…' -f 'inputs[start]=…' -f 'inputs[end]=…' -f 'inputs[chunks]=20' -f 'inputs[join]=…' -f 'inputs[post]=…' -f 'inputs[tag]=…'`.
- Download with `gh api -H "Accept: application/octet-stream" repos/ghostmodetales/Ghostmode/releases/assets/<id>`.
- Verify: `ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 <mp4>` → `1080,1920`. Then SendUserFile + the Release link. **Wait for the owner's approval before publishing.**
- PNG textures need `git add -f` (there is a global `*.png` ignore).

## Premium v3 visual upgrades (owner brief 2026-12-30). Apply to EVERY future episode
Do not rebuild the system: these are additions to `r6.py`, `r6_tex.py` and `ashwood.py`. The reference is `horror3d/itt/showcase/scene.py`.
**Hair (v3):**
- `scalp_cover()` lays 20–22 wide overlapping clumps from the crown out to a per-direction hairline (`_hairline(front, side, back)`), so no bare cap ever shows. Style layers sit on top: bob = 2 side/back layers + a swept fringe; bun = swept-back locks + face-framing strands; short = layered sides + a forward quiff; ring = grey tufts.
- The cap underneath is smaller (r×0.92) and darker (0.72× hair colour, no shine). It reads as depth between clumps. It always ends ABOVE the clump tips.
- `hair_mat`: 3 soft grooves per lock (not 7, which looks like straw), bump 0.16, a root→tip ramp, a shine band and AO crevices.
- One edge-only `fine_layer`. No flyaways (they look messy).
- QC: `itt/r6/headshot.py -- --cast kid,mom,dad,pell --out <dir>` (3/4, side and back). LOOK before using.
**Faces:** every atlas is 6144² (about 1230 px per expression) with the same construction for the cast and extras. Never mix atlas sizes in one episode.
**Clothing:**
- Textures are painted at 512 px/stud.
- `weave_over` bakes fabric micro-structure into the map: knit for hoodies and cardigans, twill for denim, plain for the rest. Skin areas stay smooth.
- `plaid()` is a real blended tartan (dark bands, darker crossings, cream over-check lines). Never use alpha rects.
- `cloth_mat`: bump from the map's own luminance (seams and stitches catch light), fibre noise, AO crevice multiply (AO 0.62→1).
**3D accessories (`Avatar._accessories`):**
- The colours come from `assets/r6/accent.json`, written by `r6_tex.py`.
- Hoodies get a rolled hood collar, a hood pouch on the back, and drawstrings with metal aglets (`r6.tube`).
- Every jeans or trousers design gets sneaker or shoe soles and toe caps.
- `watch=True` adds a wristwatch (Dad). `earrings=True` adds earrings (Mom).
- `accessories=False` turns them all off.
**Lighting:**
- `av.face_light(key=4, rim=24, side=1)` adds a soft area key in front of the face and a cool rim behind. Both are parented to the head and LIGHT-LINKED to that character only, so sets stay moody while faces read at night.
  - Use key 3–6 W on the narrator, 2–3 on the Guest (his grin must read), and 0 when a silhouette is the point.
  - Test it with `itt/r6/nightlight.py`, which renders the same shot off and on.
- `av.contact_shadow()` adds a soft radial disc under the feet that follows gait and is invisible to bounces.
- AO is in every cloth/hair shader. Exteriors use `AgX - Medium High Contrast` at exposure 0.45 with a moon sun of 0.55, a sky fill area light of 120 W and warm practicals (porch, windows, streetlights). Night skies are lavender-blue (`sky_world` top 0.02/0.03/0.09, horizon 0.12/0.1/0.22), never black.
- **f-stop floor is now 4.0** (it was 2.8). Use a negative value only for a deliberate shallow-focus reveal.
**Outdoor kit (`ashwood.py`):**
- `street(tag, length, y)`: asphalt, dashed yellow centre line, white edge lines, curbs, sidewalk slabs with joints, grass verges.
  - After `yard()`, hide `<tag>street` and `<tag>curb`, and use `fence_on=False` so they don't overlap.
- `hedge`, `bush(flowers=…)`, `flower_bed`, `hydrant`, `sign('STOP')`, `utility_poles(xs)` (crossarms, insulators, sagging wires).
- `house_details` adds gutters and downspouts, a foundation band, a brass house number, a porch-light fixture, a door mat and flower pots.
- A neighbour house goes in `with A.Set('n1', (12.5, 0.5, 0)):`.
**Motion and framing:**
- `av.idle(t0, t1, amp, seed, arms)` gives a living hold: breathing, a weight shift hip to hip, head drift. Put it under every hold longer than 1 s, then layer face, look and pose on top.
- `ease_reach` is a reach with anticipation, overshoot and settle.
- A body turn is eased: `place(t, None, rz)` then `place(t + 0.5, None, rz2, interp='BEZIER')`, with the head leading.
- `r6.frame_check(cam, [avatars], frames)` projects every head and flags edge crops, heads under the HUD/caption bands, and tiny heads. Run it with `--qc 1` before any stills (it takes seconds and renders nothing). Only a deliberate OTS edge may remain.
  - This re-implements the idea of snx mod_camqa (MIT).
- MCU in portrait: the camera is ≥ 2.2 m from a kid at 30–34 mm. Closer than that crops the head (the sensor fits the 1920 side).

## Viral ITT system v4 (owner brief 2026-12-30). Verified in EP02 "The Count"
- **Story first:** write 20 rules, test each with the five questions in `.claude/skills/in-this-town-story` (CC BY 4.0), write 3 full scripts, then pick one.
  - Run `node .claude/skills/in-this-town-story/check.mjs --seconds <s> script.txt`; it must show 0 FAIL.
  - Beats: trouble at about 35 %, idea about 64 %, twist about 74 %.
  - End on a "Now…" line plus the rule said again with one thing changed.
  - Example: `horror3d/itt/ep02/concepts.md`.
- **Characters:** SoftGB Blocky R6 rig (private, `lib/softgb.py`) with our hair (`lib/gamehair.py`) and decals/clothes (`itt/softgb/paint.py`).
  - Animation helpers in softgb.py:
    - `faces(a, tex, [(frame, expr)])` (CONSTANT-keyed face swaps)
    - `key(a, f, Head=(x,y,z), Upperarm_L=…)`
    - `walk(a, f0, f1, p0, p1)`
    - `place`, `contact_shadow`
  - Bone axes: Head Y = turn, X+ = look up, Z = tilt; arm/leg X+ = swing forward. The rest pose faces +Y.
- **Rule device on screen at frame 0:** e.g. the green 7-segment counter on the lamp (`display()` / `set_digit()` in `itt/ep02/demo10.py`). It must read with the sound off.
- **Unseen presence:** a shadow-only figure (`visible_camera/diffuse/glossy = False`, shadow kept) plus a strong sharp spot, so a second shadow appears with no caster.
- **Camera:** keyframe camera rotation as QUATERNIONS (`rotation_mode='QUATERNION'`, sign-matched). Euler keys flipped a shot through 180° mid-move.
- **Narration:** Kokoro af_heart at speed 1.24 with gaps ×0.8 gave 3.74 words/s overall (4.16 while speaking).
  - Word times come from real pauses in each line's audio (`itt/ep02/post_demo.py`, `align()`). Whisper models (huggingface.co) are blocked here.
- **Captions:** 1–3 words, Oswald 112, white with a black outline, key words yellow/red/green, MarginV 520, right margin 230. Clamp each event's end to the next event's start.
- **Render cost (measured):** the Test C street with 3 SoftGB characters, 32 lights and 2,000 objects takes about 70 s per frame at 1080×1920, spp 14, on this 4-core container.
  - 10 s ≈ 6 h here.
  - The free farm needs private rig access first; never upload the rig to the public repo, releases or artifacts.

## v6 Roblox-style look (owner brief 2026-12-31). Verified on EP02 "The Count" stills; use for every new ITT episode
- **Characters:** the SoftGB R6 rig (`lib/softgb.py`; personal+commercial use, NO redistribution: the .blend and textures live only in `/home/user/softgb_private`, never commit, upload or release them). We paint our own clothes and decals (`itt/softgb/paint.py`) and build our own hair (`lib/gamehair.py`). The "Roblox HD Faces" pack is not used.
- **Hair:** `GH_STYLE=smooth` (the default): rounded layered clumps = smooth shading + Subsurf 2 per lock, thickness ×1.45, width ×1.12 (1.7 looked drippy), soft sheen. Styles: bob, bun, short (cap + 22 hanging locks + 6 fringe locks).
- **Clothes:** `ptile()` prints on torso and sleeves: dots, gingham, hearts. One bright print per character so each one reads at a glance.
- **Cast so far:** kid (Lily), mom, pell, theo, dad, plus the residents rman, rwoman, rboy, rgirl and rgran. Add a new character as a CAST entry plus HAIR/STUD, then repaint only that character.
- **Light, LOOK D (golden dusk):** warm sun 3.2, sky fill 420, a warm street bounce 260 on faces, exposure 0.2, lamps on. Faces stay lit and the sky stays colourful. Day memories key the sun white and high, turn the sky blue and the lamps off (CONSTANT keys).
- **Town kit (`itt/ep02/town.py`):**
  - extra houses, trees and bushes, a car and a bus with doors
  - seven-segment lamp `display()` + `digits()` (key None = blank, for flicker)
  - `unseen()`: a shadow-only figure
  - props: ladder, bell, mug with steam, grocery bag with apples, stairs, peas
  - `park()`: swings, lamp, trees
  - `attach()`: props on a bone
- **Rig gotchas:**
  - `G.walk()` sets every location key to LINEAR. After all animation, set every location/rotation key to CONSTANT except the walk start keys (`finish_cast()` in ep02.py).
  - Off-stage = underground (z −60). A far spot like (40,40,0) is still inside the camera frustum.
  - The first key of a channel holds from frame 1, so key every character's frame-1 position explicitly.
  - A walk must end before the next `place()` key, or it interpolates into it.
- **Place-based rendering (no farm needed):** `ep02.py --place ST|KT|BR|PK` builds only that place and renders only its shots' frame ranges into one shared `out/frames` (resumable). Measured about 50 s/frame at 1080×1920, spp 14, 4 cores. A 136 s episode ≈ 57 h here.
  - Before starting, check that the folder has no frames from an older version: render_range skips any frame that exists.
- **QC:**
  - `--qc 1` lists which heads each shot sees (does not catch occlusion).
  - `--stills 1 --pct 50 --spp 8 [--only tag,…]` renders one still per shot; make a sheet and LOOK at it.
  - Typical misses: the camera behind a character's head, a counter insert too close, a prop out of frame.
- **EEVEE headless:** about 100 s/frame on llvmpipe (slower than Cycles). Not used.
- **Post (`itt/ep02/post.py`):**
  - procedural sounds: lamp tick, bell, two-note whistle, bus, heartbeat, breath
  - silences before the key words
  - write the raw mix as FLOAT (16-bit clipped at 0 dBFS)
  - numpy gain plus a 4× true-peak limiter (ffmpeg alimiter overshot by about 2.5 dB): −14.4 LUFS / −1.9 dBTP

## Fast render (2026-12-31): use EEVEE, not Cycles, for full episodes
- `ep02.py -- --place P --engine eevee --out out/frames_eevee` (config `lib/fastlook.py`): 3.8 s/frame at native 1080×1920 here, versus 48–50 s for Cycles.
- Bottleneck: llvmpipe geometry × shadow passes. Keep shadow-casting lights to the key lights, merge static meshes, and hide off-stage characters (never park them underground for EEVEE).
- SoftGB heads have a `hide_render` driver: hide characters only via `hide_char` (it removes the driver).
- Before any full render, benchmark with `bench/profile.py` and a 150-frame range, and check the estimate against the owner's limit. Full numbers are in CLAUDE.md, "Fast render config".

## STRICT 10-MINUTE PRODUCTION MODE (2026-12-31): default for every ITT video
- Use `horror3d/itt/fast/` (Blender bake/export once → three.js player → 4 SwiftShader browsers → `post.py --fast`) via `produce.sh` with a hard 600 s timeout. Not Cycles, not EEVEE.
- Full details and measured numbers are in CLAUDE.md "STRICT 10-MINUTE VIDEO PRODUCTION MODE". EP02 at 1080×1920 30 fps: 8 min 59 s total.
- Before a timed run: bake the places, then the per-shot QC stills sheet, then the `--every 4` benchmark → estimate. Never start a run whose estimate exceeds 10 min. Fall back to 720×1280 or 24 fps or a 45–60 s story, and disclose it.
- New places: add a light/shadow preset in `presets.json`. Keep the dynamic-object order sorted. Never toggle light visibility in the player.

## FAST PRODUCTION MODE (2026-12-31): ≤ 600 s execution per video
- Recipe and measured timings are in CLAUDE.md "FAST PRODUCTION MODE". Reference episode: `horror3d/itt/ep03/` (copy ep03.py and post.py; new shots and staging only, existing sets and cast).
- Order: TTS → parallel `EP=epNN bake_place.py` (texture cache seeded from ep02) → per-shot QC stills → one camera fix → `produce.sh` (EP, PLACES, W, H). Keep 60 s for encode and verify.
- Facing: for SoftGB rigs, R(180) faces −Y only on the street sets. In the bedroom, check the QC still; Lily in L06 came out back-on.

## Quality corrections after EP03 (2026-12-31), see CLAUDE.md "ITT quality corrections"
- Run `bake_place.py -- <P> --qc 1` for every place (≈6 s, parallel) and fix every BLOCKED/SMALL/BACK for the lead before exporting.
- Key every character with `at(a, 1, ...)` at frame 1. Add hold keys before pose changes.
- Layered clump hair for all. Lead prominent and facing camera. Scary entities through fixed smiles, head snaps and wrongness, never darkness.
- Frame 0 shows the consequence in motion. The twist is shown as a picture, re-reads line 1 and loops to frame 1.

## Permanent production fix (2026-12-31): see CLAUDE.md "PERMANENT PRODUCTION FIX"
- The fast export now carries limb poses (`rigidify`), matte strand-textured hair, Neutral tone mapping, unstretched and sharper textures, auto-hidden small blockers, frame-1 keys and proportion/missing-texture QC. All automatic.
- Template for new episodes: `horror3d/itt/ep04/` (ep04.py + post.py). Use dotted bone names for any direct pose-bone access.

## v7: locked lighting + visual corrections (2026-12-31)
- **Lighting is LOCKED** (owner approved): camfill 1.1, hemimin 1.25, ground lerp 0.45, Neutral tone mapping, anisotropy 8 in `fast/player.html`. Change it only for a named, specific defect.
- Engine defaults now on in `bake_place.py`:
  - `rbxmat` clean tiling game materials with world UVs
  - `alive` idle micro-motion on holds ≥ 24 f
  - hair subdivision 2
  - `rigidify`, `fix_first_keys`, `auto_clear`, framing QC (from the permanent fix)
- Clothing: `paint.py cloth_shade` (knit/denim/weave, folds, edge shade).
- Staging recipes that pass QC: side hug with arms low; over-the-victim's-head CU of the entity; watcher shot from outside a window; doorway OTS for a run toward camera; lamp heads ×3 + flicker for light-based rules; recolour the existing sky ramp for night.
- Reference episode: `horror3d/itt/ep05` (copy `ep05.py` + `post.py` for new episodes).

## v8 corrections (owner brief 2027-01-01, EP05 review). Use these for every new episode
Lighting stays LOCKED. Full rationale is in CLAUDE.md → "Visual corrections v8".
- **Template:** copy `horror3d/itt/ep06/ep06.py` + `post.py` (not ep05). Frame every shot with `lib/shotkit.py`:
  - `SK.frame('CU'|'MCU'|'MS', head, facing, side)`, `SK.ots(...)`, `SK.two_shot(...)`, `SK.wide(...)`, `SK.head_of(char, feet)`
  - give each shot its QC leads: a `LEADS` dict → `s['lead']`
- **QC run:** `EP=epNN python bake_place.py -- <P> --qc 1` (per-shot leads) must reach 0 problems. Checks:
  - BLOCKED, SMALL, BACK
  - CROP: a face cut by the frame edge
  - ECU: head > 42 % of the frame
  - WIDE: a close-up below 32 mm
  - NEAR: a limb within 0.6 m of the lens
  A window pane may stay BLOCKED before the auto-hide (`AUTO hide kpane`).
- **Staging:**
  - cheat two-shots out about 35°
  - OTS over the shoulder opposite a raised arm, ≥ 1.3 m back
  - "eyes down" = `Head=(-10,0,0)` (+X looks up)
  - keep entities off window mullions and transoms
- **Street:** `TW.street_extras()` now auto-populates (cars, mailboxes, bins, benches, signs, extra houses, game trees). Add watchers with `TW.residents(spawn, at, face, n, spots=...)`.
- **Materials:** rbxmat v2 (grey asphalt palette + CC0 detail maps in `horror3d/assets/cc0`, Poly Haven CC0). New set materials just need a name that matches `RULES`.
- **Entities (`lib/entity.py`):**
  - `eyes = EN.glow_eyes(a)`
  - `EN.possess(a, f, eyes, face, pose, base=..., tilt=28)`
  - `EN.eyes_on(eyes, f)`
  - `EN.wrong_stand(...)`
  - faces `grin` / `hollow`
  Show the scare (a hand raise rippling down the street, eyes lighting one by one, the double in the window), with the sound leading by 2–6 frames and a silence drop before it.
- **Hair:** `gamehair` crown layer + curled tips (own procedural asset).

## Own R6 body (2027-01-01)
When the SoftGB pack is absent, `lib/blockrig.py` (ours, same interface) is used automatically. The rebuild after a reset is: bpy venv + Kokoro + `pip3 install scipy` + `blockrig.dump_uvw` + `paint.py`. See CLAUDE.md "Own R6 body". Never tell the owner a video needs the SoftGB zip.

## Premium v9 refinement + EP01 remake (2027-01-01): see CLAUDE.md "Premium refinement v9"
- Reference episode: `horror3d/itt/ep01r/` (ep01r.py, post.py, photos.py). Copy it for any episode with in-story photos, several places, or an entity that moves closer between cuts.
- Faces: shock, panic, confused, scream, blank (faceless), void (entity), plus the earlier ones. Reactions: `lib/acting.py react()`.
- The Guest: cast 'guest' (stud 0.41), `long_limbs()`, `EN.glow_eyes`. Scares that worked: a 3-frame head snap to the camera with the void face; closer in every photo; looming beside the narrator while her eyes are shut; the faceless double holding her plush.
- Fast-mode grade `eq=saturation=1.2:contrast=1.08:gamma=1.02,unsharp=5:5:0.35:5:5:0`.
- Workflow: QC `--qc 1 --lead lily,pell,mom,dad,guest` on all places in parallel → export → one still per shot (`run.cjs --list`, 8 s) → one fix cycle → `produce.sh` (EP01: 410 s) → ffprobe → deliver. Never publish before the owner approves.
