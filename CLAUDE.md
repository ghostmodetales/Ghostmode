# Ghostmode Studio: how every video is made

This is a cloud-only pipeline. The owner works from an iPhone, so never require a personal computer, a local install or a paid service.
Stack (all free/open source): **HyperFrames** (HTML → deterministic MP4, Apache-2.0) + **GSAP 3** (free incl. all plugins)
+ **FFmpeg** (master, loudness, loop tail) + **Python/numpy** (synth SFX + mix) + **Kokoro** TTS (Apache-2.0, model from GitHub Releases).
Repo evaluation (2026-12-29, Phase 2): **WinkLore/cartoon-shorts-kit** (MIT; Remotion + three.js) runs here on CPU via swangle (`npm run check` PASS, test still OK) but its asset fetch needs dl.polyhaven.org (blocked) and its full 3D renderer needs the owner's OK before timed renders; we PORTED its measured acting/camera/hook rules (below) instead. **heygen-com/hyperframes** (Apache-2.0) = our renderer. **remotion-dev/skills**: Remotion is free for individuals/≤3-person orgs, kept as a fallback only. **2boysfromtown AI film maker** (MIT): needs a paid ChatGPT/Codex plan + local GPU (WAN 2.2/ComfyUI) → rejected as a tool, its director methods adopted. **three.js** (MIT), **GSAP** (free incl. plugins), **FFmpeg** (LGPL/GPL CLI): in use / allowed. Motion Canvas rejected (no headless render).

## Growth strategist mandate (owner, 2026-12-29) — applies to EVERY video
Role: growth strategist + viral content researcher + animation director for YouTube Shorts and Instagram Reels. Goal: organic views, retention, shares (sends), follower conversion.
Before each video:
1. Research: WebSearch (free) for current trends in animated horror-comedy shorts and platform signals. Study public hits for techniques (hooks, pacing, structure, visual tricks), never copy their content. Log the findings in `data/research.md`.
2. Read `data/performance.csv` and `data/experiments.md`: what worked for US, and which test is running.
3. Write **5 concepts** (premise, frame-0 visual, hook line, ending twist, follow reason, share reason). Score each with hookscore.py, then pick by: frame-0 visual hook, a "send this to a friend" reason, and a surprising ending. Log all 5 + the pick in STATE.md.
4. Keep the mascot (white ghost, blush, big eyes) and the blue-hoodie kid on-model. Brand: Ghostmode, horror-comedy, PG-13.
Every video must have:
- an irresistible visual hook in the first second (motion toward the character on frame 0, plus the readable hook title)
- vibrant colour and cinematic light
- expressive reactions
- camera moves
- a meaningful visual change every 1–3 s
- suspense, humour or curiosity
- a satisfying, unexpected ending
- a natural reason to follow (series/part 2/tomorrow's episode)
- a seamless loop when it fits
Copy: titles via youtube-agent (titlecheck.py), IG captions via instagram-agent (caption.py + detect.py). Honest titles only, no misleading clickbait.
After posting: add a row to `data/performance.csv` at each read (views, reach, skip, avg watch, likes, shares, comments, follows when available). Judge experiments after 48 h against the same platform's median. Run ONE variable at a time (hook type, duration, format, style, distribution).
Never: fake engagement, bought views, copyrighted music/characters/footage without permission, new costs without the owner's approval. Everything cloud-only and manageable from the owner's iPhone.

## Cartoon, not slideshow: permanent production rules (owner, 2026-12-29; proven on ghost-texting-3am v2)
- **Story in the world, not on a screen.** No full-screen phone/UI inserts. Show texts as big floating chat bubbles in the set (`bubble()` helper in `episodes/ghost-texting-3am/scenes.js`: shadow, tail, header name, fs ≥ 40 world px, flying/popping with back.out). One stylised POV shot (e.g. selfie camera) per video at most.
- **Every countdown entry is a different action AND a different shot type:** close-up, whip-pan, insert stamp, over-the-shoulder, lights-out, POV, reveal. Never two entries with the same composition.
- **The ghost acts physically:** opens doors, holds props (phone, torch), stretches its arm across the set (DrawSVG on a double-stroke path), photobombs, hides in the bed, hugs. Add expressions as overlays inside `#<p>-face` (tears, sad brows, sparkle eyes, wink, smile) via `insertAdjacentHTML`; never redraw the mascot.
- **Exaggerated reactions:** squash & stretch on an inner group (`squash()` 0.09 s hit + elastic settle), eyes 1.5–1.7×, pupils 0.4–0.5, mouth "o" scaled 1.45–1.6, flying sweat drops, sobs as repeated squashes.
- **Camera:** something moves every frame; per shot a push/pull plus a Dutch angle (camTo rot ±2–4°); snap zooms (0.14–0.35 s power4.out) + `GM.shake` on every scare; whip-pan = 0.35 s camera jump with rotation.
- **Lighting palette:** purple ambient + fairy lights (twinkle stagger), cyan phone pool, orange lamp/torch, red clock + red wash on scares, all as `mix-blend-mode:screen` radial layers that change per beat (lights-out beat: dark layer 0.94 + eyes-only layer).
- **Fill the frame:** wide shots at z ≥ 1.07; foreground/floor props (rug, toys, books, shoes) and the bed/blanket fill the bottom; selfie/POV shots put camera UI in the bottom third. No large empty areas.
- **Countdown:** `"board_style": "big"` in episode.json; each row gets `"color"` and `"icon"` (chat, block, power, camera, read; add more to `GM.ICONS`). Huge number + icon + label, slams in tilted, no small titles or pips.
- **Ending:** a twist that flips the threat into comedy (e.g. the scary ghost is just hurt you left him on read, then hugs you), then the outro card with a concrete next-episode promise and a send reason.
- **GSAP gotchas:** never tween x/y/scale on an element that has an SVG `transform` attribute (it replaces the translate/scale); wrap it in an inner `<g>` and animate that. Keep data-qa faces inside the 8% inset in every shot (`--geo`), plan camera cx/z from the face boxes.
- **Sharpness / resolution (fixed 2026-12-29):** render NATIVELY at 1080×1920 (`build.sh` uses `--resolution portrait`). Root cause of the old soft "512×910-looking" output: `.cam { will-change: transform }` made Chrome rasterise the camera layer once at 1× and stretch the bitmap when zoomed (at z≈2.1 real detail ≈514×914). **Never put `will-change` (or `transform: translateZ`) on a camera or any zoomed layer.** `finish.py` exits unless the picture is exactly 1080,1920 (no upscale/downscale anywhere). Before delivering, verify with `ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 out/<id>.mp4` → `1080,1920`.

## Make a new video
1. `cp -r studio/episodes/ghost-texting-3am studio/episodes/<new-id>` (the v2 cartoon template) then edit:
   - `episode.json`: hook, board, VO lines (`key,text,voice,speed,gap`), keywords (caption colours), SFX cues (`at` anchors like `"n3 + 1.72"`, `kind`, `stinger`), outro.
   - `scenes.js`: art + choreography on one GSAP timeline (`window.__timelines.main`). Reuse `GM.ghost`, `GM.kid`, `GM.nightStrip`, `GM.camTo`, `GM.cut`, `GM.flash`, `GM.shake`, `GM.kidFace`, `GM.talk`.
   - Delete `audio/vo/*.wav` for changed lines (tts.py makes only the missing ones).
2. Check quickly (seconds, no render):
   - `cd studio && bash tools/stage.sh <id>`
   - `node tools/qa.mjs <id> --stills 0,1.5,3,...`, then LOOK at `out/<id>_stills.jpg`
   - `node tools/qa.mjs <id> --geo` must print `GEOMETRY PASS`
3. Full build: `bash tools/build.sh <id>` (~10-14 min on 2 cores, native 1080). That runs tts → timeline → audio mix → HyperFrames render → finish.py master → QA.
4. **Self-QA is mandatory.** All 8 checks must PASS, then open `out/<id>_sheet.jpg` (every 1.5 s + every cut + outro + tail) and look for problems the checks cannot see: dark or unreadable shots, off-model faces, empty screens. Allow at most 2 fix cycles, then ask the owner.
5. Deliver: send `out/<id>.mp4` with SendUserFile, and/or push → GitHub Actions publishes a Release the owner opens on the iPhone.

## Formats
- `"format": "ranking"` (default): hook → countdown (use `"board_style": "big"`) → LIKE or SEND card / TOMORROW / FOLLOW end card (`outro.like_html` switches to a send card with a paper-plane icon). Example: `ghost-texting-3am`.
- `"format": "story"`: hook → part badge pill (`series_badge`, e.g. "STORY #34 · PART 1/2") → `#black` smash cut → PART 2 TOMORROW / red question / FOLLOW end card (`outro.headline`, `outro.question`, `outro.follow_sub`). Example: `lost-and-found-p1`.
- Per-line caption display overrides: `"subs": {"three": "3:14", "fourteen": ""}` on a VO line (`""` merges a spoken word into the previous caption word).
- Debug: `node tools/qa.mjs <id> --probe "16.4:#grab,#kd-arm"` prints real screen boxes, so you measure positions instead of guessing.
- Nested SVG parts (kid arm/head, keychains, text in a moved group) must use `transformOrigin` percentages; `svgOrigin` only for elements whose parents are untransformed.

## Locked template rules (the QA enforces them)
- 1080×1920 rendered natively (no scaling; verified with ffprobe), 30 fps, H.264 High, CRF 14 tune animation, AAC 256k, faststart, -14.5 LUFS, true peak ≤ -1.5 dB.
- Captions: ≤3 words, box x 86–850, y 1280–1460 (right 230 px clear for platform buttons); auto-fit 100→60 px with real font metrics.
- HUD: hook box at the top (frame 0, readable on the first frame); the board stays a compact top bar. Nothing marked `data-qa="face"` or `data-qa="ui"` may enter the HUD or captions or leave the 8% inset. Put the `data-qa` probe on the visible body, not on a group with clipped content.
- Pacing: hard cuts (`GM.cut`) every 1.5–4 s. Outro ≤2.5 s with motion; final 0.25 s whip/glitch to Frame 1 (seamless loop, seam diff < 4/255).
- Audio: bed silent 0.2 s before every stinger, ducked under VO and hits, cut in the outro.
- Frame 0 state: use `GM.now(fn)` or `gsap.set`, because time-0 `tl.set` is not applied on the first seek.
- `QA_EXEMPT = [[a,b]]` only for deliberate whip-zooms ≤0.4 s.
- Deterministic only: no Math.random (use `GM.rng(seed)`), no Date, no network in compositions.
- Content: PG-13, original designs only, keep the ghost mascot on-model, no game brand names/logos/UI.

## Cloud rendering (free)
- `.github/workflows/render-video.yml` runs on `ubuntu-latest` (standard 2-core runner, free).
- Triggers: a push that changes `studio/episodes/**`, or **Actions → Render video → Run workflow** (from the GitHub iPhone app or Safari).
- Output: a GitHub **Release** `video-<id>-<run>` with the MP4, contact sheet and QA json (open on the iPhone and tap the MP4), plus a 7-day artifact.
- Free limits: public repo = free minutes; private repo on GitHub Free = $12/month included (~2,000 Linux min, ~8-12 min per video), 500 MB artifact storage (Release assets don't count). With no payment method GitHub blocks at quota and never bills. **Never** enable larger runners, a spending limit above $0, or paid APIs without the owner's approval.
- Telemetry is off: `HYPERFRAMES_NO_TELEMETRY=1`, `DO_NOT_TRACK=1`.

## Files
- `studio/lib/ghostmode.{js,css}`: shared rigs, HUD, captions, FX, camera.
- `studio/tools/`:
  - `timeline.py`: VO timing, captions, anchors
  - `audio.py`: SFX + bed + ducking
  - `tts.py`
  - `stage.sh`, `build.sh`
  - `finish.py`: loudnorm + loop tail
  - `qa.mjs`: per-frame geometry, contact sheet, loop seam, loudness
- `studio/vendor/`: pinned GSAP plugins. `studio/fonts/`: Oswald (OFL).

## Studio library v1 (2026-12-29) — use these, never redraw the cast
Files: `studio/lib/actors.js` (cast), `studio/lib/sets.js` (sets, light, camera, sound words), `studio/tools/lipsync.py`, `studio/tools/refsheet.mjs` → `docs/model-sheet.png` (model sheet generated from the rig code; regenerate after any rig change and LOOK at it).
- **Kid `GM.kidPro(p)`**: full body, ground y=0, place it in a `<g transform="translate(x,1400) scale(1.15)">` inside a movable wrapper (`#kdM`). Skeleton: hip → thigh/shin/foot, lean (spine), head, upper arm/forearm/hand ×2. Joints are tweened as `attr:{transform:'rotate(a x y)'}` strings (seek-safe, nested-safe).
  - `GM.kidArm(side, tx, ty)` = 2-bone IK hand target (character coords); `GM.kidLeg` planted feet; `GM.kidPose(tl,p,t,pose,dur)` with named poses `GM.KPOSE` (stand, relaxed, cheer, shrug, pointR/L, facepalm, cower, phone, hug, handsHips, shock, think, wave, reach(x,y)).
  - `GM.kidWalk(tl,p,t,dur,dist,{root,x0,scale,run,arms,head})` planted-foot walk/run; `GM.kidJump(tl,p,t,h)` crouch→launch→tuck→land squash.
  - Faces `GM.kidFace2(tl,p,t,name|{...},{quick})` with `GM.KFACE` (neutral, happy, joy, laugh, shock, scared, gasp, angry, sad, cry, smug, deadpan, suspicious, nervous, love, think). Staged change: brows first, mouth +2 f, eyes swap inside a blink; `quick:1` = 1-frame change on a word.
  - `GM.kidLook`, `GM.kidLight(p,deg)` (face shade opposite the key light).
- **Ghost `GM.ghostPro(p)`**: identical silhouette/eyes/glints/blush to `GM.ghost`, plus two noodle arms (`GM.ghostArm`), waving hem + float (`GM.ghostIdle`), brows, `GM.GFACE` (neutral, happy, smile, shock, gasp, sad, cry, angry, smug, love, sparkle, sleepy, spooky, nervous), `GM.ghostLight`. Soft body: stretch/squash it (`GM.squash`, or an attr-transform group about the head as in ghost-problems-ep1).
- **Blinks**: `GM.kidBlink2/ghostBlink` only REQUEST blinks; call `GM.applyBlinks(tl)` once after all faces (before `animateUI`). It skips blinks within 0.3 s of a face change and reopens to that face's lid (a yoyo blink overlapping a face change froze eyes shut — found in QA).
- **Lip-sync**: `tools/lipsync.py` (run by stage/build) writes `lipsync.js` (`window.LIP[key]` = per-frame mouth level 0–3 from the voice RMS). `GM.lipsync(tl,p,key,t0,{map,rest})`. Only lip-sync characters that are on screen and speaking; narration over other shots = no mouth movement.
- **Sets**: `GM.setKitchen(p)` (fridge door, toaster, cookie jar, cabinets, lamp, clock, window, table, cake…) and `GM.setLivingRoom(p)` (bending floor lamp, sofa, cushions, bookshelf, rug, curtains, sock, remote, frames, clock). Interactive parts have ids `<p>-<part>`. Add new sets to `sets.js`, never inline in an episode.
- **Light**: `GM.lightRig(p,'day'|'evening'|'night'|'spooky')` gives `#<p>-Lamb/-Lkey/-Lfill/-Lred/-Ldark` to change per beat. **Camera**: `GM.CAM.drift/push/hit/reveal/whip`. `GM.camTo` now rotates about the framed point (a Dutch angle no longer shifts the shot).
- **Sound**: `audio.py` kinds added: boing, step, ding, squeak, slide_up/down, zip, tick, crunch, knock, hum, bubble, thump, vacuum, sneeze; `"bed": {"music": "comedy"|"mystery"}` = original procedural underscore (no samples). Comic sound words: `GM.word()` + `GM.burst()`.
- **Silent format**: `"beats": [{"key","dur"}]` in episode.json times the story without VO (`timeline.py`), `"vo": []`.
- Gotchas found in this build: inserted props need the `<p>-` prefix if code selects them that way; a `fromTo` on a persistent property applies its FROM value before it starts — use `tl.set(t)` + `tl.to(t+.001)`; time-0 camera must go through `GM.now`.

## Acting & camera rules (measured, from cartoon-shorts-kit references; MIT, re-implemented)
- Poses: in 2–6 f, hold 7–14 f, out 5–12 f. Never two big gestures at once; hands always busy; head tilt 3–6° on the stressed word. Listener stays still (breathing only).
- Faces change in 1 frame on the word; big changes staged (brows f0–3, mouth f2–6, eyes inside a 4-frame blink).
- Camera: continuous drift (still ≤ 8% of runtime); push +13–25% over 16–22 f; zoom hit +14–26% in 2–5 f only on contact; shake only on physical impact (never for emotion); whip pan 3–17 f within one place.
- Hook: frame 0 = lead + object + verb, already moving; a scale change before f40; a close-up with a clear emotion in the first second; a sound hit on f0.
- Median shot 2.5–3.4 s (QA floor 1.5 s); the world reacts within +3..+15 f; one big exaggeration per video; chain reactions +2–3 f apart; contact shadows on every character.
- Director method (adopted from the AI film-maker repo, no paid tools): answer the 5 questions (who wants what, obstacle, turn, payoff, why follow) → beats → shots; keep the 180° line and screen direction, 30° rule between cuts of the same subject, eyeline match, match on action, J-cuts (sound leads the cut), lock the cast with the model sheet first.

## Series bible (owner brief 2026-12-29: multiple recurring series, not only 3 AM ghosts)
| Series | Format | Engine of the joke | Follow reason |
|---|---|---|---|
| **Ghost Roommate** | dialogue sitcom, 2 voices, lip-sync | the ghost breaks a house rule, lies badly, makes it up in a way that backfires | EP n+1 promise on the end card |
| **Case Files** | mystery, first-person narration, a trap or clue reveal (night vision optional, at most 1 case in 3) | a whodunit where the culprit is the least expected (often the narrator); clues planted for rewatch | "Case #n+1 tomorrow" with the next mystery named |
| **Ghost Problems** | silent slapstick (music + SFX + sound words), language-free | one escalating physical chain; the ghost's soft body is the gag; role-swap ending | "#n+1 tomorrow: what should he clean/cook/fix next?" (comment prompt) |
| Rankings (existing) | countdown | "worst things to do when…" | tomorrow's ranking |
Every video: frame-0 visual hook, a reason to keep watching (question/clue/escalation), meaningful actions (characters DO things to the set), 5+ distinct shots, an unexpected payoff, a follow reason. Titles: third-person, specific event ("HE VACUUMED UP THE GHOST"), not "My ghost roommate…" or "3 AM…" (see data/research.md).

## QC checklist before delivering (Phase 5) — reject weak scenes
1. Storyboard: beats list with shot type per beat; no two consecutive shots with the same composition.
2. `--stills` at every beat + `--geo` PASS; look for off-model faces, frozen eyes, props with wrong ids, overlapping characters, dark/unreadable shots.
3. Full build: all 8 checks PASS; open `out/<id>_sheet.jpg` and inspect every cut, the outro and the loop tail.
4. Character consistency against `docs/model-sheet.png`; smoothness (no pops except deliberate hits); lighting/composition; captions readable; audio sync (hits on contact frames, lip-sync on speech).
5. `ffprobe` → `1080,1920`. Then deliver (SendUserFile + Release). Never publish a demo before the owner approves it.

## Case Files = flagship series (owner approved 2026-12-29)
Keep: first-person kid narrator, mascot ghost as Suspect #1, a clue planted for rewatches, a trap/evidence beat (hidden camera, powder, mirror, photo… night vision is only ONE option, never by default), a twist that flips the suspicion, a funny final beat. Template: `studio/episodes/case-files-ep2` (copy it for new cases).
- **Pace:** VO speed 1.12-1.18, gaps 0.15-0.5 s except deliberate action beats; one shot per line; QA floor 1.5 s per shot. Target 16-19 s total.
- **End card:** `"outro": {"dur": 1.0}` → compact card (everything lands in 0.2 s, no outro voice line). Promise the next case on it; never a long promo screen.
- **Hook:** `"hook_until": 1.9`; frame 0 is mid-action with something flying at the lens; the title asks the case question in third person.
- **Premium look (`lib/premium.js`, add `<script src="lib/premium.js">` after sets.js):** `GM.premiumDefs(p)` + `GM.detailLiving(p,{tv})` (wallpaper motif, wood grain, rug weave, fabric, occlusion, haze, floor sheen, sun shafts `#p-rays`, TV with `#p-tvOn/-tvOn2/-tvStatic/-tvGhost` + light pool `#p-tvPool`); `GM.flicker` for dynamic TV/torch light; `GM.rimOn/rimOff` rim light; `GM.dofOn/dofOff` blur `#bg` in close-ups (characters live outside `#bg`); `GM.buildPremiumFX()` + `GM.drama(tl,t)` speed lines + colour pop on every surprise close-up; `GM.fg()` out-of-focus foreground (`fgPlant`, `fgShelf`, `fgSofa`; screen-space, so never during night vision, the grayscale filter doesn't reach it).
- **Colour grade:** `"grade"` in episode.json is applied by finish.py before the loop tail (Case Files: `eq=saturation=1.16:contrast=1.045:gamma=0.985,unsharp=5:5:0.3:5:5:0`).
- Use a wall shadow (`GM.ghostBody` path + `#p-shBlur`) when the ghost passes a low light: cheap, cinematic, on-brand for mysteries.

## Delivery and the "512×910" report (2026-12-29)
Every master is checked with ffprobe: 1080×1920, SAR 1:1, H.264 High. The same file downloaded back from the GitHub Release is also 1080×1920. A 512→1080 round trip loses detail (PSNR ≈31 dB), so the picture really carries full-HD detail. The 512×910 the owner saw happens after export, in whatever app shows or saves it (likely a compressed preview of the chat attachment). To get the original on the iPhone: open the Release link (`https://github.com/ghostmodetales/Ghostmode/releases/tag/video-<id>-<run>`) in Safari, tap the MP4, then Share → Save Video. Always give the owner that link alongside the chat file.

## Animation engine v2 (owner, 2026-12-29) — permanent rules for every episode
Case Files #2 is the production baseline. **Never redesign the mascot, the kid or the brand**; upgrade the engine only. Case Files stays 15–20 s, same recurring format, humorous ending. Cloud-only, free, iPhone-manageable. Reference episode: `studio/episodes/case-files-ep3`. Load `<script src="lib/motion.js">` after premium.js.
**1. Articulation and secondary motion (`lib/motion.js`, own deterministic spring solver, no dependency)**
- `GM.secKid(p)` / `GM.secGhost(p)` register spring channels: hair tuft, wrist drag, body lean and velocity stretch (volume kept: sx = 1/√sy) on the `#<p>-sec` wrapper both rigs now have. The ghost's arms trail its body.
- `GM.bakeMotion(tl, DUR)` samples the finished timeline at 30 fps and writes the springs back as keyframes. It resets at cuts. Call it ONCE after all primary animation and BEFORE `applyBlinks`/`animateUI`.
- `GM.take(tl,p,t,pose)`: anticipation (a wind-up opposite the move plus a crouch, 0.1 s), then an overshooting `back.out` and a settle. Returns the contact time. Use it for every big gesture.
- `GM.gTake` (ghost squash/stretch/elastic), `GM.antic` (props: pull back, overshoot, settle).
- `kidJump` shadow stays on the floor (it shrinks and fades).
- **Physical interaction every episode:** characters touch each other and the set, e.g. a catch, a steer by the shoulders, a prop handed over.
- **Principles:** anticipation before every big move; squash and stretch on impacts; follow-through and overlapping action come from springs (parts settle at different times); one exaggerated pose per beat, held 7–14 frames.
**2. Lighting and compositing**
- `GM.charLightDefs(p,name,{keySide,rim,bounce,wrap})` + `GM.charLight(tl,t,sel,p,name)` give character lighting passes in one SVG filter:
  - light wrap
  - warm/cool floor bounce
  - offset-alpha rim on the side away from the key
- Define one look per lighting state (night, day, mirror) and switch it at the cut.
- `GM.contact()` two-ellipse contact shadow; `GM.reflect(id,src,axisY)` floor or mirror reflection (a mirrored `<use>` with a fade mask; re-aim the axis per shot to the character's floor line).
- Mirror shots: a live `<use>` of the kid inside the mirror clip group.
**3. Camera:** `GM.frame(tl,C,t,type,x,y,{z,dx,dy,rot,dur})`
- Presets: ews, ws, ms, mcu, cu, ecu, low, high, dutch, ots, insert. Each has its own zoom, height, angle and 2 s push drift.
- **Never the same shot type twice in a row** (`GM.checkShots()` warns). Each episode uses ≥6 types, including one low or high angle and one ECU/insert.
- Frame from the face boxes: the 8% inset includes the dutch rotation and the lean of a pose.
- `GM.parallax(sel,depth)` multiplane for foreground layers.
**4. Opening:** frame 0 is an **unexpected visual ACTION**, already in motion with something flying at the lens (ep3: the curtain rips open, toilet paper streams across the lens, the duck flies at the camera), plus a sound hit on f0. **Never a question or title card alone.** The hook title sits over the action.
**5. Sharpness and compositing**
- Native 1080, no `will-change`.
- Outlines ≥4 world px on props.
- DOF blur on `#bg` only for ECU/CU; foreground blur for depth.
- Grade + `unsharp` in episode.json. Probe every new prop's box (`--probe`) before the build.
**Research behind v2:**
- Disney's 12 principles (follow-through/overlap)
- Willett et al. 2017, "Secondary Motion for Performed 2D Animation" (follow + collision rigs → our springs)
- Klaus lighting passes (key/bounce/occlusion/rim)
- the offset-alpha rim trick (Nuke "2D Rim Light Faker")
- Petrović 2000 cel shadows (contact/cast shadow mattes)
- light wrap
Tools evaluated (all free): dynamics.js, sprung, wobble, rebound-js. Rejected as dependencies because a 60-line deterministic solver baked into keyframes is seek-safe for HyperFrames.

## Five production formats (owner, 2026-12-29: "content is becoming formulaic") — Case Files is ONE series, not the only one
Rotate them; never post the same format twice in a row. Each has its own structure, look and sound, so they don't blur together.
| # | Format / series | Structure (the joke engine) | Look + sound | Template |
|---|---|---|---|---|
| 1 | **Case Files** (mystery) | case question -> suspect -> trap/evidence -> reversal -> funny final line | narrated by the kid, mystery music, one evidence device per case (rotate: camera, powder, mirror, photo, receipt…) | `case-files-ep3` |
| 2 | **Ghost Roommate** (relatable everyday comedy) | a universal annoyance ("the toaster pops when you look away") played as a RULE OF THREE, the 3rd try flips it | sitcom dialogue, two voices, warm daylight/evening, comedy music; send reason = "the friend who does this" | `ghost-roommate-ep2` |
| 3 | **Wait For It** (unexpected plot twist) | a normal setup for 70 % of the runtime, the last 2 s re-genre the whole thing (comedy -> horror, horror -> wholesome, or a fourth-wall break) | built to rewatch: plant the twist in frame 0 | (any set) |
| 4 | **Ghost Problems** (absurd ghost/human interaction) | near-silent slapstick: the ghost's soft body is the gag (pancake, peel, stretch, lampshade), escalating rounds | sound words, comedy music, bright colour, minimal VO | `ghost-problems-ep2` |
| 5 | **Tiny Horrors** (short cinematic horror-comedy) | suspense build (slow push, creak, eyes) -> reveal -> reversal -> second reversal that is the punchline | moonlight + practical lamp/torch, drone + mystery bed, low angles, tight close-ups | `tiny-horrors-ep1` |
Anti-formula rules:
- No premise prop or set two episodes in a row (EP1 fridge -> EP2 toaster, never the fridge again soon).
- Rotate time of day and palette (warm evening / bright day / moonlit).
- Rotate the opening action type: a flying object at the lens, a character mid-leap, a body gag, a reveal.
- Rotate the ending type: a reversal, a second reversal, the fourth wall, a role swap, an absurd escalation.
- **Night vision is NOT a default.** Use it at most once in 3 Case Files and never in the other formats.
Engine v3 additions (`lib/motion.js`, `lib/sets.js`):
- `GM.smear(tl,sel,t,dur,'x'|'y')`: directional smear frames on fast moves.
- `GM.impact(tl,C,t)`: 2-frame inverted impact frame + flash on contact.
- `GM.doubleTake(tl,p,t,{beat,pose,face})` / `GM.gDoubleTake`: look away, beat, snap back with a big take.
- `GM.setBedroom(p,{night})`: a side-view bed with real space underneath, an opening closet with glowing eyes, moon window, lamp, posters, toys.
- Backgrounds are sharper: `dof` blur 9 -> 3.5, foreground blur 16 -> 9. Prefer depth from lighting/occlusion over blur; DOF only on CU/ECU.
- **Ghost scale bug:** never scale `#ghS` with transformOrigin '0px 0px' (GSAP measures from the bbox, so the ghost slides sideways). Give the inner group an id (`ghT`) and set its `transform` attribute: `translate(GX,GY) scale(s)`.
- **Depth-order trick:** to bring a character in front for one shot, add `<use href="#kdM">` later in the SVG and hide a wrapper around the original. Use the same trick to put a "still glowing" copy of a character above a darkness layer (`#ghLit`).
Testing: every new format goes through an audience test (data/experiments.md E5) and the next production slot goes to the winner, judged on real analytics only.

## IN THIS TOWN: premium 3D horror series (owner brief 2026-12-29). This is now the flagship direction
Goal: a recognisable animated horror storytelling brand set in one recurring fictional town, **Ashwood**. It is not a ghost comedy.
Bible: `docs/ashwood-bible.md` (look, locations, cast, the 5 canon rules, 10 concepts). Research and method: `data/itt-research.md`, raw rows in `horror3d/itt/research/itt_videos.tsv`.
Never copy other creators' stories, characters or footage. Never use game brand names, logos, fonts or UI. Characters are original chunky toy-like designs. The mascot Boo appears in every episode as the narrator's plush ghost.

### Story formula (every episode)
1. **Line 1 is the rule:** "In this town, …", one disturbing supernatural rule in the first 3 s. The same sentence is the title.
2. **The town has adapted:** rules boards, rituals, a neighbour who knows (EP01: Mr. Pell burns photos).
3. **Personal stake:** the first-person narrator (a girl in a blue hoodie) and her family.
4. **Escalate through 3+ discoveries,** each one a new shot or set.
5. **Twist ending** that recontextualises line 1. Close the loop: the last line repeats line 1 with a new meaning, and the last frame flows into frame 1.
Stakes come from psychology, not gore (PG-13).
Length test plan: 45–60 s / 90–120 s / 120–180 s. Research median for viral ITT Shorts is about 137 s. Never trim everything down to 20 s.

### Pipeline (all free, cloud, iPhone-manageable)
| Step | Tool | File |
|---|---|---|
| Script | `script.json` (key, speaker n/p/m, text, gap) | `horror3d/itt/<ep>/script.json` |
| Voice | Kokoro (Apache-2.0); narrator af_heart, Mr. Pell bm_george, Mom af_bella. ElevenLabs free tier has NO commercial licence, so never use it for VO | `horror3d/itt/tts.py` → `vo/*.wav` + `vo/timing.json` (`lines[]`: start, dur, trim) |
| In-story photos | Blender stills + PIL ageing (fade, cast, vignette, grain, orange date stamp, sepia + scratches for old prints) | `photos.py` → `photos_post.py` → `assets/ph_<k>.png` |
| 3D scene | Blender 5.0.1 as `bpy` (GPL), Cycles CPU, AgX Punchy, 1080×1920 @30 fps, motion blur (START), DOF on the camera target | `horror3d/itt/<ep>/scene.py` |
| Render farm | GitHub Actions matrix, 20 standard runners (public repo = free). Each job renders a contiguous frame range and encodes a CRF-8 segment | `.github/workflows/render-3d.yml` |
| Post | numpy synth score/SFX (no samples), VO placement + ducking, ASS captions (Oswald OFL), grain/vignette, loudnorm −14 LUFS, H.264 High CRF 16 | `horror3d/itt/<ep>/post.py` |
**Dispatch** (`gh workflow run` is blocked here; use REST):
`gh api -X POST repos/ghostmodetales/Ghostmode/actions/workflows/render-3d.yml/dispatches -f ref=main -f 'inputs[script]=horror3d/itt/ep01/scene.py' -f 'inputs[end]=2911' -f 'inputs[chunks]=20' -f 'inputs[post]=horror3d/itt/ep01/post.py' -f 'inputs[tag]=itt-ep01'`
The result is a prerelease `<tag>-<run>` with the MP4, `captions.ass` and `mix_raw.wav`. Download assets with `gh api -H "Accept: application/octet-stream" repos/.../releases/assets/<id>`; `gh release download` uses GraphQL, which is blocked.
Measured: about 38 s/frame on a runner for a simple street. Scene build is about 10 s (after the bmesh fix). A 97 s episode is about 2,900 frames, about 145 frames per job.

### Libraries (`horror3d/lib/`)
- `hz.py`: core toolkit.
  - `new_scene`, materials (`mat`, `mat_wood`, `mat_wallpaper`, `mat_plaster`, `mat_image`, `mat_emit`, `mat_glass`).
  - **Geometry is data-API only:** `cube`, `cyl`, `sphere`, `icosphere`, `plane`, `grid` are built with bmesh. Never add `bpy.ops` primitives in loops: ops in a 2,000-object scene took the build from 10 s to 7 min.
  - `light`, `key`, `key_hide`, `key_energy`, `key_emit`.
  - `Cam` (`shot` = hard cut into a move, `hold`, `set_shake`).
  - `ghost_mascot` (Boo), `uncanny_head`.
- `folk.py`: the Ashwood rig.
  - `Folk(name, design, loc, rot_z, **overrides)`. Designs: kid (bob hair, blue hoodie), mom, dad, pell.
  - Face atlas, 16 expressions: `face(t, expr)`, `blink`, `talk`.
  - Joints in degrees: `pose(t, **J)`.
  - `reach(t, side, target)`: 2-bone arm IK. The target is in set space, evaluated from f-curves, with no frame_set.
  - `walk`, `place`, `look`, `breathe`.
  - `guest()`: the entity, with the same joint API.
  - Faceless variant: hide `<name>_faceshell`.
- `ashwood.py`: set kit.
  - `Set(name, offset)` context: everything built inside is parented to a set root, so local coordinates and animation keys stay valid.
  - Environments live 2 km apart. `show(frame, [names])` keys cast visibility (`c_*` sets); environments stay visible.
  - Builders: `house`, `yard` (front and side fences, corner trees), `streetlight`, `radio_tower`, `sky_world`, `bedroom`, `kitchen`, `photo_shop` (photo wall + hero frame, rules board, burn bucket with flames, darkroom red), `print_card` (prints/polaroids), `lamp`, `window`, `text`.
- **Visibility gotchas:**
  - Collections' `hide_render` is NOT animatable.
  - An empty's `hide_render` does not hide its children. Use `vis_tree(root, spans)` for props built from several objects.
  - Objects with their own hide keys are skipped by `show()`.

### Direction rules for 3D episodes
- One shot per VO line or half-line; never the same composition twice in a row. Inserts (photos, the rules board, a polaroid) alternate with character shots.
- Mix close-ups, low angles and point-of-view shots.
- **Camera paths must not pass through a character.** Two black frames in EP01 QC were exactly that. Check every OTS/POV path against character positions (heads at about z 1.2–1.75).
- Hide the entity in plain sight: out of focus behind the narrator, by a window, at the edge of a photo. Reveal him fully only rarely.
- Light by location: dusk blue and sodium streetlight outside, warm tungsten and darkroom red in the shop, moonlight at night, golden day for memories, bright morning for the "normal" kitchen.
- Flash pops (a camera-parented area light) are the series' visual signature, synced to the shutter SFX.
- Captions: 1–3 words, Oswald Bold 108, white with a dark outline. Key words are coloured (rule words yellow, danger words red, night words blue). Pell/Mom lines are tinted italic. The top tag reads "IN THIS TOWN · ASHWOOD · EPISODE n" for the first 3.6 s.

### QC (mandatory before delivery)
1. Stills of every shot: `python scene.py -- --stills <60% of each shot> --pct 20 --spp 8`. Make a contact sheet, LOOK at it, and fix black frames, misses, occlusions and unreadable inserts. EP01 needed 4 cycles.
2. Run `photos.py` and check the photo sheet: the entity must be visible and must progress clearly from photo to photo.
3. Post: `ffprobe` must say `1080,1920`. Check the loudness, then pull frames at caption moments and inspect them.
4. Deliver: send the MP4 via SendUserFile and give the Release link. **Never publish an ITT episode before the owner approves it.**

## R6 premium production system (owner approved 2026-12-29). This is the permanent ITT visual foundation
- The full how-to is in the skill `.claude/skills/ghostmode-horror/SKILL.md`. Read it before any ITT work.
- **Never replace** the Blender/Cycles engine, the r6 rig or the cast. Refine them only.
- **Rig:** `horror3d/lib/r6.py`.
  - Layered bezier hair locks over a short cap, with downward strand noise (horizontal bands read as a helmet).
  - Face atlas v2: 25 expressions, 5×5 at 4096. The fear set has small irises with white all round and down-turned open mouths; a wide toothy mouth reads as a grin.
  - The Guest: scale 1.38, long arms, fingers, stitched grin, black-hole scream.
  - Helpers: `gait` (walk/run, faces the travel direction), `reach`, `look`, `tremble`, `recoil`, `hold`, `hug`. `place()` is CONSTANT by default.
- **Look:** spp 14 + adaptive 0.03 (same quality as spp 24, ~35 % faster), exposure +0.3, brighter dusk/inside/morning looks.
  - f-stop floor 2.8 (negative value = deliberate shallow focus).
  - The demo bedroom shots (A–E) are the reference for close coverage.
- **Render farm:** `render-3d.yml` now takes `start` and `join`, so a 2,900-frame episode runs as two 20-job parts that each fit the 340-min job limit.
- **Research:** pacing study (public metadata only, nothing watched) in `data/itt-research.md`; Blocko raw rows in `horror3d/itt/research/blocko_shorts_2026-12-29.tsv`.

## Premium v3 look (owner brief 2026-12-30). Permanent for all future ITT episodes
- The goal is premium blocky-avatar horror quality. **Keep** the engine, skills, R6 rigs, the storytelling format, the blue GhostModeTales hoodie and the protagonist. The niche is strictly scary supernatural In This Town stories: disturbing rules, psychological suspense, escalating danger, unpredictable endings. No comedy.
- Every v3 upgrade is listed in `.claude/skills/ghostmode-horror/SKILL.md` → "Premium v3 visual upgrades":
  - scalp-covering layered hair
  - 6144 face atlases for everyone
  - 512 px/stud woven fabric and a real tartan
  - 3D hood, cords, soles, watch and earrings
  - light-linked face key + rim per character, and contact shadows
  - f-stop floor 4
  - the street kit and house details
  - `idle`/`ease_reach`
  - the `frame_check` framing QC
- Reference scene: `horror3d/itt/showcase/scene.py` (a 7 s night street, release `itt-r6v3-showcase-<run>`).
- Workflow per episode: `--qc 1` (framing) → stills sheet → fix → farm render → ffprobe `1080,1920` → deliver for approval. **Never publish without the owner's approval.**

## Viral ITT system v4 (owner brief 2026-12-30). Current direction
- **Niche:** strictly scary "In This Town" stories. Full method: `.claude/skills/ghostmode-horror/SKILL.md` → "Viral ITT system v4".
- **Story skill:** `.claude/skills/in-this-town-story` (viewgum, CC BY 4.0, rev 010d5ba4). Its checker reads files only.
- **Research:** `horror3d/itt/ep02/research.md`.
  - Reference videos: only titles (oEmbed) and three YouTube preview frames each were accessible; nothing was watched.
  - town-story-engine was rejected: it fetches real Roblox catalogue items.
  - The Version Six kit was not obtainable: the owner needs to send the link.
- **EP02 "The Count":**
  - Story and plan: `concepts.md` (20 rules, 3 scripts), `script.json`, `vo/`, `shotplan.md`.
  - The first 10 s demo: `demo10.py` + `post_demo.py`.
  - The owner asked for the full episode on 2026-12-31 ("complete Episode 2", "Render here only"). Publishing still needs their approval.

## v6 Roblox look + EP02 full production (owner brief 2026-12-31)
- Read the skill `.claude/skills/ghostmode-horror/SKILL.md`, section "v6 Roblox-style look". It covers:
  - SoftGB R6 rig + our hair, prints and decals (the SoftGB files never leave `/home/user/softgb_private`)
  - LOOK D golden dusk
  - the town kit
  - place-based rendering here, without the farm
  - the true-peak limiter
- EP02 "The Count": `horror3d/itt/ep02/ep02.py` (all 69 shots) + `post.py`; render with `render_all.sh` (resumable). The hook shows the consequence in the first second: a man under a lamp that reads 2 is gone, his bag drops and the lamp reads 0.
- Still pending from the owner: the Version Six Animated Shorts Kit link (not reachable here). ytpuller.com is blocked.

## Fast render config (owner brief 2026-12-31: "58 h is unacceptable", target ≤ 30 min, max 60 min)
**Bottleneck (measured, EP02 street, 1080×1920, this 4-core cloud box, no GPU):**
- Cycles path tracing is ~96 % of the 48–50 s per frame (scene build 6 s once, per-frame sync ~2 s). 4 spp still costs 19 s. Cycles is never used for full episodes again.
- EEVEE runs on Mesa llvmpipe (software GL). Its default settings cost ~100 s/frame. It is bound by **geometry × shadow passes**, not pixels: 50 % resolution only saved ~20 %.
  - 36 shadow-casting lights (each point light is a 6-face shadow cube)
  - 2,353 objects
  - 411 k subdivided tris (10 characters incl. off-stage ones underground)
**Config = `horror3d/lib/fastlook.py`, `ep02.py --engine eevee`:**
- `lean_eevee`: 1 TAA sample, no raytracing, no AO, no motion blur (game look), shadow resolution 0.25, PNG compression 15.
- `lights_opt`: shadows only on the key lights (`KEY_SHADOW`: sun/moon, street lamps, kitchen pendant + shadow key, park lamp). Window glows, porch lamps and digit glows light the scene without shadow maps.
- `join_static`: static, unanimated meshes are merged per material (1,228 joins on the street).
- `offstage_hide()`: characters parked at z < −30 get hide keys instead of being drawn underground.
- `render_ranges`: each shot renders as ONE animation job (shaders compile once, saves ~20 %). `use_overwrite=False` skips finished frames, so a stopped render resumes per shot (scene-level cache).
**Benchmark (5 s hook, frames 1–150, native 1080×1920): 565 s incl. build = 3.8 s/frame**, 13× faster than Cycles. Skins, hair, prints, decals and colours are kept. Lost: the bloom halo on emissive digits, lamp light pools and bounce light (no GI). Full EP02 = 4,097 frames ≈ **4.3 h here**: the 60-min target is NOT reachable on one 4-core box (it needs ≤ 0.88 s/frame).
**Only free way to ≤ 60 min = parallel runners:**
- Public repo, 20 × 4-vCPU runners: ~20 min. Impossible, because the SoftGB rig/textures may not be redistributed.
- A private repo holding the SoftGB files: GitHub Free gives 2-vCPU runners and 2,000 min/month. Estimated (NOT measured) ~35–40 min wall clock and ~600 runner-min per episode.
- Either way needs the owner's explicit OK to store the SoftGB files there.
**Rules:** `ep02.py hide_char` now removes the SoftGB head's `hide_render` DRIVER (a driver beats keyframes). That bug left a floating head + contact shadow after the hook vanish in the first 362 Cycles frames (kept in `out/frames/`, not reused). Benchmark any new scene with `bench/profile.py -- <PLACE> <frame> eevee+lean,seq20+opt` before a full render, and never start a full render whose estimate exceeds the owner's limit without their OK.

## STRICT 10-MINUTE VIDEO PRODUCTION MODE (owner brief 2026-12-31). Permanent for every ITT video
Every complete video (narration, animation, render, captions, audio mix, final MP4) is made in ≤ 10 min wall clock, with a hard 600 s timeout. Phase budgets: narration 1 min, prep 1 min, render 7 min, post 1 min. Never start a config whose benchmark estimate exceeds the deadline. If none fits, stop and explain. Don't promise. Disclose the real specs and timings.
**Pipeline (`horror3d/itt/fast/`, all free, CPU only):**
1. `bake_place.py -- <PLACE>` (Blender, ONE-TIME per episode/place, cached, NOT inside the 10 min; EP02 total ≈ 5 min).
   - Builds the place from `ep02.py --list` and splits meshes into dynamic and static (sorted by name, because tracks.bin slots must match meta).
   - Bakes procedural colours (Cycles DIFFUSE COLOR in an isolated BAKE scene, cached).
   - Hair subdivision is capped at 1 (25 k → 6 k tris per hairstyle).
   - Exports `scene.glb` + `meta.json` + per-frame `tracks.bin` (camera, objects, visibility, lights, emission, sky, face expressions).
   - Output goes to `/home/user/softgb_private/fast/<ep>/<PLACE>/`. It contains SoftGB data, so NEVER commit it.
2. `player.html` (three.js 0.188, MIT): replays the tracks.
   - Lambert materials + the SoftGB face overlay on UV1, AgX tone mapping.
   - Statics are merged per material and per 8 m cell (frustum culling).
   - Light changes go through intensity, never visibility (visibility changes recompile shaders).
   - Per-place light/shadow presets live in `presets.json` (shadow maps only where the story needs them; shadows refresh every 2nd frame).
3. `run.cjs`: one Chromium (SwiftShader) PER worker, 4 workers. Frames are encoded as PNG in the page. Flags: `--list/--only/--every` for QC.
4. `ep02/post.py <frames> <out> --fast`: mix + captions + x264 veryfast CRF 16; ffprobe asserts the frame size.
5. `produce.sh` runs phases 1–4 with `timeout 600` and prints the PHASE timings. `W=1080 H=1920 ./produce.sh` for native 1080.
**Measured, EP02 (4,097 frames, 136.5 s), this 4-core box:**
- 720×1280: render 238 s (58 ms/frame), total **4 min 44 s**.
- 1080×1920: render 452 s (110 ms/frame), total **8 min 59 s**. Delivered as EP02.
- Benchmark with `--every 4` first: sampled runs carry extra job-load overhead, and the full run was ~0.9× the sampled rate.
**QC (≈15 s):** `node run.cjs --list <55 % frame of every shot> --w 720 --h 1280 --preset presets.json`, contact sheet, LOOK. That found the bus scrambled by a track-order mismatch.
**Trade-offs vs Cycles/EEVEE (disclose):**
- No GI/bounce light.
- No bloom on emissive digits.
- Fewer shadow-casting lights.
- Hair at subdivision 1.
- 1-sample MSAA.
Kept: SoftGB skins, prints, faces, hair shapes, colours, sets, story, narration, captions.

## FAST PRODUCTION MODE (owner brief 2026-12-31, second brief). Permanent: max 600 s total EXECUTION per video
Rules: no new research, skill installs, engine rebuilds, character models or environments. No demo videos, and at most ONE quick QC fix cycle. Reuse the cast, hair, clothes, sets, lighting presets and the horror story skills. Keep the last 60 s for encoding and verification: never start a step whose estimate passes 540 s. Prefer 1080×1920 @30; fall back to 720×1280 @24. Fit the story length to the measured capacity (≈110–120 ms/frame at 1080 incl. load → ~45–60 s stories leave room for one fix cycle). If even a short complete episode can't fit, stop and report the bottleneck.
**Measured bottleneck (this 4-core box, no GPU):**
1. Pixels: SwiftShader CPU WebGL, ~75 % of each frame is draw. Done with one persistent browser per worker × 4, scenes loaded once per job, PNG encoded in the page.
2. Blender export: `frame_set` costs ~37–73 ms/frame on the street to record tracks, and the cached bake still re-unwraps UVs (~52 s on the street). That's the next thing to cache (save the bake UVs as .npy).
**Real-time capture vs our method:** real-time screen capture would need 30 fps live. SwiftShader draws one 1080×1920 frame in ~300–450 ms per browser, so a live capture would drop or stretch frames. Deterministic frame stepping in 4 persistent browsers (≈9 frames/s total) IS the fastest correct method. FFmpeg (x264 veryfast) is not the bottleneck: 32 s for 46 s of video.
**Recipe (EP03 "Next Door", the reference run):**
1. `script.json` (≈18 lines, ≈46 s), then `python3 ../tts.py .` (Kokoro, 55 s).
2. `epNN.py` = copy of ep03.py: new shots and staging only, on the existing ST/KT/BR/PK sets.
3. Seed `/home/user/softgb_private/fast/epNN/<P>/tex` from ep02 (texture cache).
4. `EP=epNN python bake_place.py -- <P>` for all places IN PARALLEL (88 s).
5. QC: one still per shot with `run.cjs --list` (7 s), contact sheet, LOOK, fix cameras once (re-export 84 s).
6. `EP=epNN PLACES=ST,KT,BR W=1080 H=1920 ./produce.sh` (render 165 s + post 32 s).
**EP03 timings (execution only):** TTS 55.5 + export 88.4 + QC 7.4 + fix re-export 84.0 + render 165.4 + post/ffprobe 31.6 = **432 s**. Without the fix cycle it would have been 348 s. Authoring (writing the script and shots) is separate and is disclosed separately.

## ITT quality corrections (owner brief 2026-12-31, after EP03). Permanent; FAST PRODUCTION MODE and the 600 s cap stay unchanged
Reuse all existing assets, skills and sets. No research, no engine rebuild, no new tools. Scary In This Town niche only, cloud-only, zero cost.
1. **Framing QC is mandatory and automatic (built):** `EP=epNN python bake_place.py -- <P> --qc 1 [--lead lily]` builds the place and exits in ~6 s; run all places in parallel BEFORE the export. At 25/55/85 % of every shot it reports:
   - `QC BLOCKED`: rays from the camera to a character's head are blocked by a tree, pole, porch post, shutter or another character.
   - `QC SMALL`: the protagonist's head is < 6 % of the frame height.
   - `QC BACK`: the protagonist faces away.
   Fix every BLOCKED/SMALL/BACK for the lead before exporting. On EP03 it caught Theo behind a porch post, the copy behind a shutter, and Theo behind Mom.
2. **Every character gets an explicit `at(a, 1, loc, rz)` key at frame 1.** A rig's first location key is held back to frame 1, so without it a character stands where it will be later. That was EP03's L06 bug: Lily sat on the bed at the frame edge instead of standing at her window. Also add a hold `pose(a, next_key - 1, ...)` before any pose change so BEZIER bones don't drift during the previous shot.
3. **Protagonist prominent:** the lead's head is ≥ 6 % of the frame and inside the central 70 %. Never back-on unless the shot is deliberately "from behind" (then sell it with the head turned, not the full back). One protagonist close-up with a clear emotion every 3–4 shots.
4. **Hair:** every character uses the reusable layered clump hair (`lib/gamehair.py` v6, scalp-covering layers, downward strands; never a smooth shiny helmet). The fast export caps hair subdivision at 1 for speed, so get smoothness from more and thinner clump layers in the asset, not from subdivision. Check hair in the QC close-ups.
5. **Stretched textures:** baked procedural maps use a smart-project UV and a texture size chosen by area (max 1024). Long floors, porches and decks can come out stretched or blurry. For those, use the tiled image materials (`mat_wood`/`mat_plaster` with real tiling) or flat game colours instead of a low-resolution bake, and compare the QC still against the EEVEE/Cycles look. Not implemented yet: the next episode that uses such a surface fixes it in the set kit once, and the cache keeps it.
6. **Faces and poses:**
   - Use the full expression set (neutral, smile, uneasy, scared, terrified, blink) with contrast between characters in the same frame.
   - One readable silhouette pose per line: arms off the body, head tilt 3–6° on the stressed word. Hold 7–14 f, change in 2–6 f. Big changes are staged in this order: brows/eyes (face swap), then head, then arms.
   - Listeners breathe, never freeze. `tremble()` only for fear.
7. **Frightening entities (PG-13, no gore):**
   - Reuse the r6 Guest (scale 1.38, long arms, stitched grin, black-hole scream), `TW.unseen` shadows and the copy-double idea.
   - What makes them scary: an unblinking fixed smile; a 3-frame head snap toward the camera; being slightly wrong (scale 1.05–1.1, arms too long, standing too still); being closer each time we cut back; under-lighting or one hard key from below; never fully shown until the reveal.
   - The sound leads by 2–6 frames, and a silence drops out just before each scare.
8. **Bright, crisp Roblox look:** keep LOOK D / bright sets and vibrant clothes. The horror comes from the rule, the staging, the entity and the sound, never from darkening the screen.
9. **Opening 3 s:**
   - Frame 0 shows the rule's consequence already in motion (someone taken, a head snapping round, something wrong in a familiar place).
   - The rule line finishes by 3 s.
   - A close-up of the protagonist reacting by 1 s, and a sound hit on f0.
   - Something moves toward the camera.
10. **Final twist:** it re-reads line 1. Plant the clue on screen in the first third (EP03: the left hand) and pay it off visibly. Show the twist as a picture, not only in narration. End on the exact composition of frame 1 with the new meaning, so the replay loops. Add one last unsettling beat in the final 0.5 s (a blink, a smile, a light turning on).

## Owner preference (2026-12-31): send videos, never screenshots
Whenever showing the owner work in progress, a fix or a QC result, send a short MP4 clip (even 10 s, made from the frames already rendered, e.g. `ffmpeg -framerate 30 -start_number <f0> -i f_%04d.png -frames:v 300 ...` + VO/mix if available), never still images or contact sheets. Contact sheets and stills are for Claude's own internal checks only.
- EP03 fixed re-render (2026-12-31): framing QC → 0 problems on all places; ~434 s execution (narration cached). Lessons: run `--qc 1 --lead lily,theo` (every character with a story beat in the shot, not only the narrator; the BACK check missed Theo's breakfast shot when only Lily was a lead). For small fixes, delete only the changed shots' PNGs and rerun `produce.sh`: run.cjs renders only missing frames (155 frames = 24 s).

## PERMANENT PRODUCTION FIX (owner brief 2026-12-31 "fix the system once"). Applies automatically to every episode
Root causes found in the source, fixed in code (not per video):
1. **Stiff characters / poses lost (biggest):** SoftGB limbs are skinned (Armature modifier), and the fast GLB export never carried the skeleton. Every arm, leg and torso pose (walks, knocks, waves, sitting) was silently dropped; only the whole body slid around. Fix: `bake_place.py rigidify()` re-parents each rigid R6 part to its dominant bone in rest pose, so its per-frame world matrix (incl. bone scale) is recorded. Proven on EP04: knocking arm, grab, seated legs, stretched arms.
2. **Moulded plastic hair:** `gamehair.hmat` was roughness 0.48 + sheen, with no texture, and the clumps were puffy (TK 1.45). Fix: matte (roughness ≥ 0.8, specular 0.22), our own generated strand map (lengthwise strands, darker roots, lighter tips) on a per-lock `strand` UV, slimmer clumps (TK 1.18, WK 1.0).
3. **Washed-out colours:** the player's AgX tone mapping desaturates game colours. Fix: Neutral tone mapping (`CFG.agx` restores AgX).
4. **Stretched textures:** procedural wood/brick/plaster use Object coordinates, so on a scaled box the pattern stretched with the scale. Fix: the export applies object scale into static meshes before baking (1 unit = 1 m everywhere).
5. **Blurry floors/walls:** texture size came from area classes (max 1024) and anisotropic filtering was 1. Fix: texel density ≈300 px/m (128–2048) and anisotropy 8. Cache key bumped to v2: the street rebaked once (375 s, cached for all future episodes).
6. **Obstructions:** the framing check only reported them. Now the export AUTOMATICALLY hides a small scenery blocker (tree, pole, post, shutter, bush, prop; < 4.5 m) for exactly the shots where it covers a face (`AUTO hide`). Walls, houses and other characters are still reported for a camera fix.
7. **Frame-1 position bug:** fixed automatically (`fix_first_keys`, using `spawn_loc` stored by `softgb.spawn`).
8. **Bone-name trap:** SoftGB bones are `Upperarm.L` (dot). `G.key` maps `_`→`.`; any direct `pose.bones.get()` must do the same, or it silently does nothing.
**Automated QC now in every export (`bake_place.py`):** `QC BLOCKED/SMALL/BACK` (framing, per shot at 25/55/85 %), `QC PROPORTION` (rig scale vs the cast standard, ±10 %), `QC MISSING` (texture files), `RIGID` count. `post.py` asserts resolution, fps and loudness via ffprobe. Not automated yet (disclose): limb-through-object clipping, foot sliding, caption-over-face placement.
**Cost of the sharper look:** render 116 → 177 ms/frame at 1080 (anisotropy + bigger textures). A ~46 s episode is still ≈7.5 min total.
**EP04 "After Midnight" (reference for the corrected system):** `horror3d/itt/ep04/` (ST + KT). Normal run = TTS 75.7 + QC 6.2 + export 81.3 + render 245.3 + post 34 ≈ **443 s**. Debug hook: `BP_HOOK=<file.py>` runs a script inside the built scene and exits.
**Writing rule for limb poses now that they work:** check arm poses in the QC stills, since they're visible now (before, they never were).

## Reference comparison: EP04 vs Gneef / Blocko / Kip Stories (2026-12-31)
Evidence: 24 YouTube preview frames at 1080×1920 (`i.ytimg.com/vi/<id>/oar1-3.jpg`, i.e. 25/50/75 % of each Short) for Gneef J0OQXSo1chk, RVszt4A-ucc, crvPRFMpKLA; Blocko -beUznWX4Xs, 07uw177LEx8, 3_rWk--euqA; Kip Stories DR5lWsiVR1g, gzGATcOnUYw. Nothing was watched; only these frames were seen.
Differences found (and what limits each one):
1. **Characters:** the refs are made in Roblox itself with catalog/UGC avatars: modelled accessories (beanies, beards, hats, glasses, bags), artist-made hair meshes, clothing templates with painted shading, folds and knit/denim texture, and exaggerated custom face decals (huge eyes, dark rings, strong brows). Ours: the correct R6 body (SoftGB), but few accessories, flat print clothing and simpler faces. **Limit: the asset library, not the renderer.** Catalog assets can't legally be used, so matching this means building our own library to that standard.
2. **Lighting/materials:** the refs use Roblox's bright ambient and soft front light, so faces are never in shadow. **Fixed in the engine:** `player.html` "ROBLOX LIGHTING" (camera-riding shadowless soft key, `camfill` 1.1, ambient floor `hemimin` 1.25, bright ground ambient; `CFG.rbx=0` = old look). Before/after clip: `ep04/out/fast/compare_lighting.mp4`.
3. **Environments:** the refs have densely dressed rooms and streets (classroom desks, posters, furniture, snow, trees, many extras). Ours: sparse kitchen, blotchy wallpaper, empty corners, ceilings in frame. **Limit: the set library.**
4. **Framing:** the refs use eye-level MCU/CU at roughly 35–50 mm, the head in the upper-middle third, faces filling the frame, sometimes a soft background. Ours: wide 22–26 mm, low or high angles showing ceilings, cut-off heads. **Limit: shot authoring.** Fixable with fixed framing presets.
5. **Entities:** the refs use purpose-built monster models (porcelain doll head, a shadow creature with glowing eyes, a toothed mask, a stitched mascot). Ours: a normal avatar with stretched arms. **Limit: the asset library.**
6. **Animation:** the refs have Moon-Animator-style exaggerated keyed poses. Ours: limb poses only reached the video from 2026-12-31 on (`rigidify`), still sparse.
Render engine verdict: three.js/SwiftShader can draw this look (Roblox itself is a simple rasteriser); the gap is assets and art direction. Viable zero-cost route (needs the owner's approval as a one-time job > 10 min): our own catalog-quality accessory/clothing/face/entity library in Blender, plus CC0 set-dressing packs from allowlisted hosts (KayKit / Quaternius; licences to verify before download).

## APPROVED LIGHTING: LOCKED (owner, 2026-12-31). Permanent default for every video
The owner approved the AFTER soft facial lighting. **Do not modify the lighting system again unless a specific defect is detected** (and name the defect first). The config lives in `horror3d/itt/fast/player.html`, on by default:
- Camera-riding soft key ("camfill"): DirectionalLight 0xfff4e8, intensity **1.1** (`CFG.camfill`), offset +1.2 up / −0.8 right / −1.0 back from the camera, aimed 4 m ahead, no shadow. It reads the camera from `cam.matrixWorld` (the camera is matrix-driven).
- Ambient floor: `hemi.intensity = max(…, CFG.hemimin ?? 1.25)`; ground colour `hemi.groundColor.lerp(hemi.color, 0.45)`.
- **Neutral** tone mapping (`CFG.agx` restores AgX), anisotropy 8.
- `CFG.rbx=0` = the old look; use it only for diagnostics.
A per-episode SKY colour (story time of day), practical lamps going on and off, and story light keys are staging, not the lighting system.

## Visual corrections v7 (owner brief 2026-12-31, after the lighting approval). Built into the engine; automatic for every episode
1. **Clean game environments (`fast/rbxmat.py`, run by `bake_place.py`, `--rbxmat 0` = off):** static surfaces whose material name matches a category (brick, siding, shingle, planks/floor/deck, paint/wallpaper/plaster, slabs/sidewalk/curb, asphalt, grass) get a generated tiling game texture plus world-scale box UVs. The tile size is in metres, and the tint is the surface's previous average colour. No blotchy noise bakes, no stretching, the same palette. Log: `RBXMAT n surfaces`. Add new set materials to `RULES` instead of baking noise.
2. **Clothing materials (`itt/softgb/paint.py cloth_shade`):** knit ribs on hoodies/cardigans, denim twill on jeans, a fine weave elsewhere, top-light gradient, template edge shading, soft folds at the waist/elbows/knees; skin stays flat. Repaint: `python3 paint.py /home/user/softgb_private/peek/uvw.json /home/user/softgb_private/tex` (41 s). The previous textures are backed up in `softgb_private/tex_v6`.
3. **Hair:** the export subdivides hair at level 2 (`--hair 1` = old), for smooth layered silhouettes. Matte strand texture as before.
4. **Natural movement (`bake_place.py alive()`, `--alive 0` = off):** any bone hold of ≥ 24 frames on the head, upper torso or upper arms gets subtle in-between keys (breathing, head drift, arm sway; deterministic phase per character). Characters never freeze on screen.
5. **Framing:** the QC (`--qc 1 --lead <everyone with a beat>`) still blocks the export plan. Fix every face BLOCKED/BACK/SMALL with a new ANGLE, not a nudge. What worked on EP05:
   - a 2-person hug seen from the side and above the arms (arms at 45° around the back, not at head height)
   - counting/inspection over the victim's head into the entity's face
   - the "watcher" shot from outside a window (an auto-hidden pane, the camera offset from the mullion)
   - an OTS from a doorway down a path for a run toward camera
6. **Readable story props:** practical lights the story depends on must read at phone size: lamp heads scaled up (`slbulb` × 3), a night sky (recolour the EXISTING world ramp; `A.sky_world` adds a second ramp that the export ignores), and a flicker pattern (off/on/off/on/off over 7 frames) synced to a click SFX.
7. **Scary ITT storytelling stays:** the rule in line 1, the town adapted, a clue in the first third shown as a picture (EP05: Mom smiling while "screaming"), a twist shown as a picture (the real Mom outside the window), the last shot = the frame-1 composition with the new meaning, and a final 0.5 s beat (the porch light clicks off).

**EP05 "Ten Seconds" (reference, `horror3d/itt/ep05/`, ST + KT):** 16 lines, 40.8 s, 1238 frames, 1080×1920 @30.
- Normal production run = `produce.sh` **163 s** (render 139 s at 112 ms/frame, post 24 s) + Kokoro 41 s + QC 7 s + export 60 s ≈ **4.5 min**.
- This first build took 6 extra QC export cycles (~6 min) because of new staging: hug, counting, the window shot and lamp readability.

## Visual corrections v8 (owner brief 2027-01-01, EP05 review). Permanent; automatic for every episode
Lighting is NOT touched (still locked). Each item is a source or asset fix, not an episode tweak.
1. **"Oversized arms" / R6 proportions:** measured in Blender, the SoftGB body IS correct R6 (head 1.28 cubed; arms/legs 1.07×1.07×2.14; torso 2.14×1.07×2.14 studs). The giant arms came from wide lenses close to a character, arms raised straight at the lens, and the old `long_arms` trick. Fixes, all automatic in `bake_place.py framing_qc`:
   - `QC NEAR`: any character part within 0.6 m of the lens.
   - `QC WIDE`: a lead close-up shot below 32 mm.
   - `long_arms` is retired for new episodes; the entity kit (item 8) replaces it.
2. **Black roads → stylised asphalt:** `fast/rbxmat.py` v2 has fixed palettes (asphalt (0.36,0.37,0.40) grey, slabs, bark), so the old 0.05 near-black `asph` material can never return. It adds rules for road, bark/trunk, leaf/canopy, roof, pave/path and porch.
3. **Repetitive/flat textures:** every rbxmat category is now modulated by a real **CC0 photo detail map**:
   - Maps are in `horror3d/assets/cc0/*.png`, 512 px greyscale, high-passed, tiling.
   - Source: Poly Haven, CC0, licence checked; sources are listed in `assets/cc0/LICENSE.md`; rebuild with `assets/cc0/build_cc0.py`.
   - ambientCG was rejected: its download host is blocked by the proxy.
   - Organic surfaces (brick, shingle, grass, asphalt, leaves, bark) use the photo detail only; man-made surfaces get the drawn pattern × the detail.
   - New props with no bake cache use their material's base colour (`_basecol`), so they get the same game materials.
4. **Trees:** `ashwood.game_tree(tag, loc, h, kind='round'|'pine', seed, leaf)`:
   - faceted low-poly catalog-style trees: a tapered trunk, branch stubs, and 3 tiers of faceted clumps in 3 leaf shades (pine = 4 stacked cones)
   - used by `yard()` (every 3rd tree is a pine) and `town.tree()`
   - materials are `gtbark` / `gtleaf*`, which get CC0 bark/leaf detail
5. **Populated streets:** `town.populate()` runs automatically from `street_extras()`:
   - 6 parked cars
   - mailboxes and wheelie bins on both sides
   - 2 benches and 3 signs
   - 4 more houses at the ends of the street
   - 6 more trees
   `town.residents(spawn, at, face, n, spots=)` spawns background residents (rman, rwoman, rgran, rboy, rgirl) who stand and watch; spots are per episode.
6. **Hair:** `gamehair` 'bob' and 'short' get a crown layer (chunky locks radiating from the whorl) and tips that curl outward more (×1.35). This uses only our own procedural hair, so there are no licence questions. No third-party hair asset with a commercial licence was found on the allowed hosts; catalog hair can't be used.
7. **Composition (`lib/shotkit.py`):** frame every character shot FROM the planned head position: `frame('CU'|'MCU'|'MS'|'WS', head, facing, side)`, `ots(...)`, `two_shot(...)`, `wide(...)`, `head_of(char, feet)`. It uses eye level, 35–65 mm, the head in the upper third, and has no ECU preset. New exporter checks:
   - `QC CROP`: a face turned to the camera is cut by the frame edge.
   - `QC ECU`: a head fills more than 42 % of the frame.
   - **Per-shot leads:** `s['lead']`. OTS foregrounds and deliberate backs are not leads, so they don't raise false BACK or SMALL warnings.
   - **BACK bug fixed:** since `rigidify` the head is bone-parented and the face is the head's local **−Z**. The old check measured the up axis.
   Staging rules:
   - **Cheat out:** two characters face each other about 35° open to the camera side, never pure profile.
   - An OTS goes over the shoulder **opposite** a raised arm, ≥ 1.3 m back.
   - Head bone +X looks **UP**; "eyes down" is `Head=(-10,0,0)`.
8. **Frightening entities as pictures:** two new face decals in `paint.py` (repaint with the usual command):
   - `grin`: white-ringed unblinking eyes and a too-wide stitched smile
   - `hollow`: void eyes with a pinprick and a tear streak
   The kit is `lib/entity.py`:
   - `glow_eyes(a)` + `eyes_on`: emissive eyes on the Head bone. They need `matrix_parent_inverse` = the bone-tail matrix, or they land at the origin.
   - `possess(a, f, ...)`: hollow face, eyes ignite, a 3-frame head snap with too much roll, and the body grows 8 %.
   - `wrong_stand`: the uncanny slow head roll.
   - `closer`.
   Scares are shown (a whole street raising hands and grinning, eyes lighting one by one), not only narrated.
**EP06 "Wave Back" (`horror3d/itt/ep06/`, ST + KT, 16 lines, 41.2 s, 1248 frames):** the first episode built on v8.
- QC: 0 problems on both places after 4 staging cycles.
- Measured on 2026-12-31 before a container reset: export ~150 s (both places in parallel), `produce.sh` **230 s** (render 198 s at 159 ms/frame, post 31 s), −14.3 LUFS, ffprobe 1080,1920,30.
- That MP4 was lost when the cloud container was replaced (outputs and `softgb_private` are never committed). Re-render after the environment rebuild: `EP=ep06 PLACES=ST,KT W=1080 H=1920 ./produce.sh`.
- Known weak point: the glowing eyes only appear after the eye-parenting fix (in the code now, not yet seen in a render).
**Environment rebuild needed after a container reset** (nothing in `/home/user` outside the repo survives):
- Blender `bpy` 5.0.1 venv at `/home/user/bpyenv`.
- Kokoro TTS model.
- The owner's SoftGB zip unpacked into `/home/user/softgb_private`. It is licensed, so it must never be committed; the owner re-uploads it.
- `paint.py` repaint.
- Seed the texture caches (first street bake ≈ 6 min).

### Rebuilding the tools after a container reset (measured 2027-01-01: under 30 s in total, all free)
1. Blender: `pip3 download bpy==5.0.1 --no-deps --python-version 3.11 --only-binary=:all: -d <dl>`, then `uv venv -p /usr/bin/python3.11 /home/user/bpyenv` and `uv pip install -p /home/user/bpyenv/bin/python <dl>/bpy-5.0.1-*.whl numpy pillow` (4 s).
2. Kokoro: `pip3 install kokoro-onnx soundfile`; the model files `kokoro-v1.0.onnx` and `voices-v1.0.bin` come from `github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/` and go in `~/.cache/kokoro` (5 s).
3. Player: `npm pack three@0.188.0` unpacked to `/home/user/fastr/three` (MIT, 1 s). Playwright Chromium is preinstalled.
4. **SoftGB (only the owner can restore it):** the owner attaches the purchased "Roblox Starter Rigs" zip in chat, and it is unpacked to `/home/user/softgb_private/in/`. Then repaint with `itt/softgb/paint.py` and do the first street bake (~6 min, cached afterwards). It is never committed.

## Own R6 body: no SoftGB needed (2027-01-01, owner: "make a video and send it here without anything")
- `horror3d/lib/blockrig.py` is our own classic-R6 block body, built entirely in code and kept in the repo, so it survives container resets. Proportions in studs: legs 1×1×2, torso 2×1×2, arms 1×1×2, and a rounded-cylinder head 1.2×1.2.
- It copies SoftGB's interface exactly: the same object names, bones (Root, Uppertorso, Head, Upperarm.L/R, Upperleg.L/R), axes, Armature-modifier skinning and material nodes ('Image Texture', 'Face Texture', 'Mix.001'). The episodes, `paint.py`, `bake_place.py` and `player.html` all run unchanged.
- `softgb.spawn()` uses it automatically when the SoftGB .blend is missing, or with `RIG=block`, and logs `RIG=block`.
- Textures: `blockrig.dump_uvw('/home/user/softgb_private/block_uvw.json')` (bpy), then `python3 itt/softgb/paint.py /home/user/softgb_private/block_uvw.json /home/user/softgb_private/tex` (70 s, all 10 characters).
- Post needs `pip3 install scipy` after a reset.
- **EP06 "Wave Back" rendered on it (2027-01-01):**
  - framing QC: 0 problems on ST and KT
  - export: ST 342 s (first street bake, cached now), KT 32 s
  - render: 197 s at 158 ms/frame, 1248 frames at 1080×1920
  - post: 33 s, −14.3 LUFS, true peak −2.0 dBTP, ffprobe 1080,1920,30, 41.17 s
  - The glowing entity eyes show in the render (copy close-up and the end loop).

## Premium refinement v9 + EP01 "The Guest" remake (owner brief 2027-01-01). Permanent for every ITT episode
The approved R6 demo (EP06 on our own `lib/blockrig.py` body) is the permanent visual foundation. Don't replace the renderer, skills or rig. Refine them only.
What was added (source and asset fixes, automatic for every episode):
1. **Hair (`lib/gamehair.py` v9, `GH_PIECES=1` default):** on top of the clump layers, bob/short get 26/18 thin twisted separate locks with uneven tips, lift and flare, plus nape wisps and 4 two-tone fringe pieces. Outcome in this render: the fringe and side locks read as separate pieces in the close-ups, but the top still reads partly as a cap. The next step is more crown pieces (not yet done).
2. **Faces (`itt/softgb/paint.py`):**
   - New decals: `shock` (ring eyes, tiny pupils, tall O mouth), `panic` (ring eyes, lifted inner brows, open mouth with top teeth, sweat drop), `confused` (one brow up, wavy mouth), `scream`, `blank` (faceless: transparent decal) and `void` (the Guest's black-hole eyes and mouth).
   - Dark under-eye rings on scared/terrified/panic/scream.
   - Repaint: `python3 itt/softgb/paint.py /home/user/softgb_private/block_uvw.json /home/user/softgb_private/tex` (90 s).
3. **The Guest (cast 'guest'):** stud 0.41 (≈2.1 m), black suit with red tie, grin/void faces, `EN.glow_eyes`. `long_limbs()` scales both arm bones ×1.32 (rigidify records bone scale).
4. **Reactions (`lib/acting.py`):**
   - `react(pose, face, a, f, name)`: the face leads, then anticipation, then +15 % overshoot at f+5, settling at f+9. Names: flinch, cower, panic, shock, confused, scream, freeze, backstep.
   - `run()` sprint and `grab()` reach.
   - No elbows on R6: never use arms-up (≥110°) for "hands over face". It reads as cheering. Fear while sitting = head down (-22) and arms 60–70° forward.
5. **Grade (post, fast mode):** `eq=saturation=1.2:contrast=1.08:gamma=1.02,unsharp=5:5:0.35:5:5:0`. It gives richer contrast without darkening; the lighting system is untouched.
6. **In-story photos are real renders:**
   - PHOTO shots are single frames after the story (`END_STORY < f ≤ END`) in the episode file.
   - Render them with `node run.cjs --places ST --list <frames> --w 1080 --h 1440`, then age them with `ep01r/photos.py` (crop to 4:3, fade, warm cast, vignette, grain, orange date stamp, sepia + scratches for old prints).
   - The result is `assets/ph_*.png`, which the shop wall, counter prints, the slid photo and the fridge photo use.
   - Build order: ST → photos → PS/KT/BR → BR photo → BR again.
   - Use `ph(tag)` for placeholders on the first build.
7. **New set pieces:**
   - a rules board with readable text (`A.text`, rot `(R(90),0,R(90))` for a left wall)
   - the photo shop needs a front wall (the room shell has none, and reverse shots saw a grey void)
   - a picket fence
   - `lie_key()` (lying pose: euler (90°,0,−90°))
   - `scale_key()` (age a child by stud, CONSTANT)
8. **Staging rules learned:**
   - Only put a character in the shots they belong to (`park_off` per shot). Otherwise they stand between the lens and the subject (QC NEAR/BLOCKED).
   - A photographer POV camera needs the photographer parked.
   - A porch post between the camera and the entity: move the entity, not the camera.
   - An OTS in a small kitchen: back 0.75, shoulder 0.55.
**EP01 "The Guest" remake (`horror3d/itt/ep01r/`, places ST/PS/BR/KT):** 32 lines, 84.0 s, 2,520 story frames, 49 shots, 1080×1920 @30.
- Narration: Kokoro at speed 1.16, 84 s (the old cut was 96 s).
- QC: 3 framing cycles.
- Export: ST 110 s, others ≈ 60 s in parallel (texture caches seeded from ep06).
- `produce.sh` **410 s** (render 324 s at 128 ms/frame, post 86 s).
- −14.4 LUFS, true peak −2.0 dBTP; ffprobe h264 High 1080×1920, 30 fps, 83.97 s.
- Story: rule → the town adapted (Pell, rules board, burning) → 4 prints with the Guest closer (trees → fence → lawn → steps) → twelve: he is gone → 1987 → the photo under the door → the faceless girl in her hoodie → the final shot repeats frame 1's composition with Lily where the Guest stood. In the last 0.5 s she wears his grin and her eyes light.

## roblox-reels horror method (owner brief 2027-01-01: "stop modifying our engine, adopt playlikemen/roblox-reels-skill")
Production folder `reels/empty-chair/` = a copy of `skills/roblox-reels/templates/hat-town/` from **playlikemen/roblox-reels-skill, MIT, pinned rev fd5397d9f4dd28640caabd70c4ccf7bcf8c03047** (clone in `/home/user/rr_src`, not in the repo). The skill's SKILL.md, references and scripts are copied to `reels/skill/` with its LICENSE. The old engine (`horror3d/`, `studio/`) is untouched.
- **Kept from the template (unchanged machinery):** Remotion 4.0.553 + @react-three/fiber + three 0.170, `kit.ts` (toon ramp, ink hulls, canvas textures), `chars.ts` Char rig (6-block R6 proportions, painted faces, blink/talk), the Director/SHOTS/camAt camera grammar (smootherstep keys, creep, flip-kicks, flash), `W(line, word)` voice clock, stills.mjs, captions.py, short_qa.py, sheet.sh.
- **Added (additive only):** expressions blank/cry/scared/sad; `hoodie` look option (folded hood, pocket, drawstrings, ghost emblem; no proportion change); `world.ts` dining rooms (ours + Millers + Parks, 34×26 room, moods evening/dark/candle/morning); `story.ts` shots via `aim(look, yaw, dist, rise, fov)` plus `sit`, `chairOut`, `eat`, `walk`; stills.mjs reads `BROWSER_EXECUTABLE`.
- **Cloud deviations (disclose every time):**
  - Kokoro via kokoro-onnx (same v1.0 voice af_heart): `tools/tts_onnx.py`. The PyTorch `kokoro` package and the faster-whisper model both need huggingface.co, which this environment blocks.
  - Word times: `tools/words_kokoro.py`. Line spans are exact (each line is synthesised alone); words are placed by phoneme count and snapped to energy minima. The output format is the same words.json.
  - Sound: `tools/mix_chair.py`, all synthesised. The template's bundled mp3s have NO licence, so never use them.
  - Remotion's own browser download (remotion.media) is blocked: use `--browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
- **Run:** `cd reels/empty-chair && npm install && SCALE=0.6666667 KEYS="EMPTY,CHAIR,..." bash tools/build_chair.sh af_heart 1.2`. That's the template's 7 steps, with captions made before a single caption-overlay encode (x264 CRF 16 slow, AAC 256k). Stills QC: `BROWSER_EXECUTABLE=... node stills.mjs out/stills/a_ <frames> 0.5` (25 stills in 15 s), then `sheet.sh` and LOOK.
- **Measured on this box (4 cores, 15 GB, no GPU, swangle software GL):**
  - Template Hat Town at 1080: 0.27 s/frame.
  - Our room at 1080: 0.355 s/frame; at 720: about 0.31 s/frame (render time is mostly fixed per-frame cost, not pixels).
  - Full "The Empty Chair" run at 720×1280 @30, 1290 frames: **575.6 s total** (voice 17.7, words 0.5, sound 4.5, captions 39.8, frames 467, encode 36, QA 10).
  - 1080×1920 @30 does NOT fit 600 s (frames about 475 s + encode about 80 s + captions about 80 s + voice about 20 s). **Bottleneck = CPU software-GL rasterising in Remotion.** 1080 needs an ≈40 s story, fewer meshes/draw calls or more cores.
  - Perf rules already in: draw only the room in shot; one candle point light; lights that are off are removed from the shader.
- `deliver/` holds the master MP4, QA report, build log, captions.json and the sound cue sheet. `node_modules/` and `out/` are not committed.

## R6 cast on the roblox-reels engine (owner brief 2027-01-01, after "The Empty Chair"). PERMANENT production system
The template's square-head block characters looked like Minecraft, not Roblox. The owner's rule: keep the template's workflow, narration sync, camera system and render efficiency, and swap in the best character assets from our R6 system. Never build another generic block-character system. Reference production: **`reels/sneeze/`** ("Don't Sneeze"). Copy it for every new episode: new `story/script.txt`, `src/hat/world.ts` (sets) and `src/hat/story.ts` (shots and acting), plus a `tools/mix_<ep>.py`.
- **Characters = our R6 cast:**
  - Sources: `horror3d/lib/blockrig.py` (rounded R6 head, correct R6 proportions), `lib/gamehair.py` (layered clump hair + strand texture, subdivision 2), `itt/softgb/paint.py` (clothing prints with knit/denim/fabric shading, classic face decals: neutral, smile, uneasy, scared, terrified, panic, shock, scream, confused, blank, blink, grin, hollow, void).
  - Exported by `horror3d/itt/fast/export_r6.py -- <out> <chars>` (9 s, RIG=block, no SoftGB files).
  - Loaded by `reels/*/src/hat/r6.ts`. A `Char` with `Look.r6 = "<char>"` hangs our meshes on the template's pivots (hips/head/armL/armR/legL/legR), so all template poses work unchanged.
  - `setFace()` maps template expression names to our decals. The face decal is blended through uv1, like player.html.
  - Cast heights follow the R6 studs: `root.scale = STUD[char] / 0.254`. `Look.tint` multiplies the body texture (e.g. the straw scarecrow).
- **Game look, no outlines:**
  - `kit.ts SOFT = true`: `toon()` returns Lambert and `ink()` does nothing, so there's no toon ramp and no black outlines anywhere.
  - `kit.gmat(colour, cat, rx, ry)` uses our v8 game surface maps: `fast/rbxmat.py` pattern × Poly Haven CC0 detail, exported by `itt/fast/export_gamemat.py` to `public/mat/`. Categories: planks, floor, paint, brick, siding, shingle, grass, slabs, bark, leaves, asphalt.
- **Approved soft facial lighting (locked) is reproduced in `HatTown.tsx`:**
  - a camera-riding shadowless DirectionalLight 0xfff4e8 × 1.1, offset +1.2 up / −0.8 right / −1.0 back in metres (× 1/0.254 studs), aimed 4 m ahead
  - ambient floor `hemi ≥ 1.25`
  - Neutral tone mapping
- **Assets after a container reset:** `bash reels/sneeze/tools/assets.sh` rebuilds `public/r6` and `public/mat` in about 2 min. They are gitignored because they're regenerable.
- **Build:** `cd reels/sneeze && npm install && FPS=30 SCALE=0.6666667 KEYS="..." bash tools/build_r6.sh af_heart 1.23`:
  - voice (Kokoro, kokoro-onnx) → word times → FRAMES computed from the voice → synthesised mix → captions → frames → one encode → short_qa
  - QC stills first: `node tools/shot_frames.mjs` prints one frame per shot, then `BROWSER_EXECUTABLE=... node stills.mjs out/stills/a_ <frames> 0.5`, then `sheet.sh` and LOOK.
- **ROOT-CAUSE SPEED FIX (the canvas DPR):**
  - react-three-fiber clamps the canvas DPR to [1, 2], so with Remotion `--scale 0.667` the 3D was still rendered at 1080×1920 and downscaled. That's why "720" cost the same as 1080, in the Empty Chair as well.
  - `HatTown.tsx` now passes `dpr={window.devicePixelRatio}`. It halved the frame cost (0.47 → 0.23–0.29 s/frame at 720).
  - Measured first and ruled out as the cause: hair triangles (level 1 vs 2), anisotropy, 1024 vs 2048 textures, character shadows and browser count (2/3/4).
- **Measured, "Don't Sneeze" (19 lines, 133 words, 213 wpm, 1160 frames, 720×1280 @30):** **446 s total** (voice 15.5, words 0.4, sound 3.2, captions 34.8, frames 338, encode 44, QA 9). ffprobe h264 High 720×1280 30/1 yuv420p, AAC 48 kHz, 38.67 s. Loudness −14.1 LUFS, peak −1.0 dBFS. No silences and no held frames.
  - 1080×1920 @30 still doesn't fit: a real 1080 render is about 0.5 s/frame, about 580 s of frames alone.
  - The 24 fps fallback exists (`FPS=24`) but wasn't needed.
- **Staging rules learned (R6 has no elbows):**
  - Never put a hand at the nose or mouth: the arm block covers the face. Fear = both hands clutching the blanket (`nose()`), plus the face decal.
  - Sitting and lying in bed pivot at the hip joint (`inBed(c, a)`: `hips.position.y = -2`, `root.rotation.x = a`, legs `-PI/2 - a`).
  - Prone under a bed: `prone()`.
  - Kneel to look under something: `kneel()`.
  - `place()` must set `root.visible = true`, because `park()` hides.
  - Keep porch roofs above window tops.
  - Cameras must never sit inside a character (the "alone" POV was inside the kid's head).
- **Word timing:** faster-whisper 1.1.1 (MIT) is installed, but its model download needs `cas-server.xethub.hf.co` / `us.aws.cdn.hf.co` (still blocked; huggingface.co itself is allowed). Until those are allowed, `tools/words_kokoro.py` is used (exact line spans, phoneme-weighted words).

## v10 reference-matched look (owner brief 2027-01-01: "stop interpreting the style from descriptions; use Gneef's *Never Be Caught Awake At Night* as the primary visual reference"). PERMANENT for the reels engine
- **Reference evidence:** YouTube Short `J0OQXSo1chk` (Gneef, 174 s, about 36 M views).
  - Accessible frames: the 3 full-resolution previews `i.ytimg.com/vi/<id>/oar1-3.jpg` (1080×1920) and the player storyboard (89 frames, one every 2 s, 101×180, spec in the watch page's `playerStoryboardSpecRenderer`).
  - The video stream (`*.googlevideo.com`) is blocked, so the video itself was NOT watched.
  - Frames live in the scratchpad only. Never commit another creator's frames.
  - Method for future references: fetch oar1-3 + the storyboard, make a REF-vs-OURS sheet of matching shot types, measure colour, and fix from the differences.
- **Differences measured and fixed, with the asset replaced rather than tweaked:**
  1. **Hair:** the reference uses chunky faceted solid-colour meshes. Our strand-textured locks were replaced by `reels/sneeze/src/hat/hairmesh.ts`: procedural low-poly hair, one saturated colour, flat shading, a cap plus pointed locks. Styles: messy, bob, short, long, bun, spiky, curly; `noFringe` for entities. Set per character with `Look.hairMesh = {style, color, seed, clip}`. The exported strand hair is skipped, which also removes ~130 k vertices per character.
     - QC rules: fringe tips stop at the brow line. The cap stays at crown height on the sides, because a low cap crossed the cheeks in 3/4 views. Side locks start ≥ 1.2 rad from the face direction.
  2. **Faces:** the reference uses bold classic decals. `reels/sneeze/tools/faces_rbx.py` (our own drawings) gives:
     - solid black eyes with one glint, no lashes, no white sclera in fear faces
     - thick rounded strokes; "o" mouths and outlined white-teeth mouths
     - "u" closed eyes and "> <" squeezed eyes
     - features 1.5× the old size (the reference's eyes are ~14 % of the head width)
     Same 14 names and the same uv1 canvas, so the engine is unchanged.
  3. **Entity:** the reference uses a designed monster. The recoloured R6 "Guest" was replaced by `src/hat/entity.ts` "the Under-Thing": a smooth ivory porcelain head 1.5× an R6 head, hairline cracks, round glossy black eyes, nose slits, a too-wide stitched smile, lank black faceted hair, a thin dark body and very long arms with four fingers. `under.curl(t)` makes the fingers creep.
     - Faces are canvas-texture swaps: hunt, breath, grin, void, trapped (her pupils and tears inside it after the swap).
     - Use it with `new Char(L({ entity: "under" }))`; all pose helpers work.
     - QC history: a grey almond-eyed first version read as an "alien" and was redesigned.
  4. **Materials:** `tools/make_rbxmat.py` (pure numpy) adds `fabric` (soft stockinette knit for bedding and soft furnishings), `woodgrain` (dark reddish planks with drifting rings, pores, seams and butt joints) and `plastic` (flat smooth walls). Walls are flat pastel (`#e6ad97`), not the noisy paint map. Bed and floor use woodgrain; mattress, pillow and blanket use fabric.
  5. **Light and grade:**
     - Night is a violet ambient (hemi `#b9a8ff`/`#4b3c6e`, moon `#a79cff`) with a near-black navy sky. The locked camera key is unchanged.
     - The post grade `GRADE` in `tools/build_r6.sh` was calibrated on frames: ours measured median value 0.11–0.45 with low blue vs the reference's 0.38–0.72. Grade: `eq=gamma=1.32:saturation=1.3:contrast=1.05,colorbalance=rs=-0.07:gs=-0.02:bs=0.13:rm=-0.05:bm=0.11:rh=-0.02:bh=0.05,unsharp`.
     - **Bug fixed:** `HatTown.tsx` read `camera.matrixWorld` before it was updated, so the soft key used the previous frame's camera (wrong light on the first frame of every cut, and in every still). It now calls `camera.updateMatrixWorld(true)` first.
  6. **Framing:** reaction close-ups now fill the frame with the head, like the reference. Pinch 3.9, sneeze 6.0 from a low angle (rise −1.6) so the face stays visible as the head snaps forward, final 4.2. The face is turned ≥ 70° toward the lens unless the character is looking at something.
  7. **Animation / VFX:** a deterministic sneeze-spray particle burst (`World.sprayAt`, round droplet sprites) and the entity's finger creep.
  8. **Horror storytelling:** a posted town law on her door ("TOWN LAW: SLEEP ALONE / LOCK YOUR DOOR / NO SNEEZING AFTER MIDNIGHT"), like the reference's posted bedtime law. The scare is a designed monster face in CU, not narration.
- **Assets after a reset:** `bash tools/assets.sh` now also runs `faces_rbx.py` and `make_rbxmat.py`. Hair and entity are code, so no files are needed.
- **Measured "Don't Sneeze" v10 (same script, voice and captions):** full `build_r6.sh` **464 s** (voice 19.4, sound 4.2, captions 36, frames 328, encode 66, QA 10). The final grade re-encode alone took 65 s, the same cost as the encode phase. 720×1280 @30, 1160 frames, 38.67 s, −14.1 LUFS, no held frames. Master: `reels/sneeze/deliver/itt-dont-sneeze-v10-720p30.mp4`; the earlier cut is kept beside it.
- **Still different from the reference (honest):**
  - 720p, not 1080: 1080 doesn't fit 600 s on this box.
  - Our sets are smaller and less dressed: no street with lamps and crosswalks, no large set pieces like the reference's factory.
  - The reference is lit brighter in the engine itself, while ours reaches it partly through the post grade.
  - No Moon-Animator-style keyed acting library yet (poses are code).

## "Don't Sneeze 2: Closest" (2027-01-01): first sequel on the v10 baseline (owner: "V10 is now our permanent production baseline")
- **Locked by the owner:** graphics, character models, rendering engine, lighting and animation system stay exactly v10. New episodes change only the story, shots, acting, small set props and the sound cue sheet.
- Folder `reels/sneeze2/` = a copy of `reels/sneeze/` (node_modules and public hard-linked with `cp -al`, both gitignored). Changes: `story/script.txt`, `src/hat/story.ts` (new SHOTS and Director), one prop in `world.ts` (Mom's armchair, seat top 2.36 = seated R6 hip height), `tools/mix_sneeze2.py` (new cues), `TAIL` frames (70, the held last beat) in `build_r6.sh`/`story.ts`.
- Retention/share/comment design: frame 0 = the possessed girl's head snapping to the lens over the trapped monster; a standalone recap in lines 1–2; the stakes in one word ("Closest."); a payoff (swap back); a revelation (it whispers in her voice from under Mom's chair); an open ending ("And Mom has a cold." + Mom's pre-sneeze breath). The pinned-comment question is in `deliver/post.md`.
- Staging learned: seated R6 = legs −90° at the hip with the root on the floor; an over-the-shoulder from behind a standing character must be offset ≥ 1.5 m from the line between the lenses and the subject; lying-on-the-floor close-ups look from the feet side so the face reads upright; a kneeling look under the bed needs head −1.2 against lean 1.05 so the face shows through the gap. A single still can come out blank (assets not loaded yet): always render ≥ 2 frames.
- Measured: normal production run **358 s** (voice 12.6, sound 2.8, captions 29.5, frames 249, encode 55, QA 8); 720×1280 @30, 1098 frames, 36.6 s, −14.1 LUFS, no held frames. Authoring and QC (3 still cycles, one full re-run after the first master) are separate and were about 15 min.
