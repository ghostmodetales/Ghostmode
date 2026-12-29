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
