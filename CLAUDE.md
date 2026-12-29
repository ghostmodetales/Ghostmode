# Ghostmode Studio: how every video is made

This is a cloud-only pipeline. The owner works from an iPhone, so never require a personal computer, a local install or a paid service.
Stack (all free/open source): **HyperFrames** (HTML → deterministic MP4, Apache-2.0) + **GSAP 3** (free incl. all plugins)
+ **FFmpeg** (master, loudness, loop tail) + **Python/numpy** (synth SFX + mix) + **Kokoro** TTS (Apache-2.0, model from GitHub Releases).
Rejected: Remotion (company licence over 3 people), Motion Canvas (no headless render), three.js (only for future 3D shots; slow without GPU).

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
- **Sharpness:** `build.sh` renders supersampled (`--resolution portrait-1440p`, override with `GM_SUPERSAMPLE`) and `finish.py` downsamples with lanczos to native 1080×1920, CRF 14, `-tune animation`.

## Make a new video
1. `cp -r studio/episodes/ghost-texting-3am studio/episodes/<new-id>` (the v2 cartoon template) then edit:
   - `episode.json`: hook, board, VO lines (`key,text,voice,speed,gap`), keywords (caption colours), SFX cues (`at` anchors like `"n3 + 1.72"`, `kind`, `stinger`), outro.
   - `scenes.js`: art + choreography on one GSAP timeline (`window.__timelines.main`). Reuse `GM.ghost`, `GM.kid`, `GM.nightStrip`, `GM.camTo`, `GM.cut`, `GM.flash`, `GM.shake`, `GM.kidFace`, `GM.talk`.
   - Delete `audio/vo/*.wav` for changed lines (tts.py makes only the missing ones).
2. Check quickly (seconds, no render):
   - `cd studio && bash tools/stage.sh <id>`
   - `node tools/qa.mjs <id> --stills 0,1.5,3,...`, then LOOK at `out/<id>_stills.jpg`
   - `node tools/qa.mjs <id> --geo` must print `GEOMETRY PASS`
3. Full build: `bash tools/build.sh <id>` (~10-14 min on 2 cores, supersampled). That runs tts → timeline → audio mix → HyperFrames render → finish.py master → QA.
4. **Self-QA is mandatory.** All 8 checks must PASS, then open `out/<id>_sheet.jpg` (every 1.5 s + every cut + outro + tail) and look for problems the checks cannot see: dark or unreadable shots, off-model faces, empty screens. Allow at most 2 fix cycles, then ask the owner.
5. Deliver: send `out/<id>.mp4` with SendUserFile, and/or push → GitHub Actions publishes a Release the owner opens on the iPhone.

## Formats
- `"format": "ranking"` (default): hook → countdown (use `"board_style": "big"`) → LIKE or SEND card / TOMORROW / FOLLOW end card (`outro.like_html` switches to a send card with a paper-plane icon). Example: `ghost-texting-3am`.
- `"format": "story"`: hook → part badge pill (`series_badge`, e.g. "STORY #34 · PART 1/2") → `#black` smash cut → PART 2 TOMORROW / red question / FOLLOW end card (`outro.headline`, `outro.question`, `outro.follow_sub`). Example: `lost-and-found-p1`.
- Per-line caption display overrides: `"subs": {"three": "3:14", "fourteen": ""}` on a VO line (`""` merges a spoken word into the previous caption word).
- Debug: `node tools/qa.mjs <id> --probe "16.4:#grab,#kd-arm"` prints real screen boxes, so you measure positions instead of guessing.
- Nested SVG parts (kid arm/head, keychains, text in a moved group) must use `transformOrigin` percentages; `svgOrigin` only for elements whose parents are untransformed.

## Locked template rules (the QA enforces them)
- 1080×1920 native (rendered supersampled at 1440×2560, lanczos down), 30 fps, H.264 High, CRF 14 tune animation, AAC 256k, faststart, -14.5 LUFS, true peak ≤ -1.5 dB.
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
