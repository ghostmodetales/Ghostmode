# EP02 research log (2026-12-30): what was checked, and how

Honesty rules: nothing below claims a video was watched. "Seen" means only the material named in each row.

## 1. Reference videos (owner's list)
**Access:**
- YouTube's watch pages hit a consent wall from this cloud container, and I did not work around it.
- Per video I could get two things: the title and channel through YouTube's public oEmbed endpoint, and **three auto-generated preview frames** (`i.ytimg.com/vi/<id>/hq1-3.jpg`, taken at roughly 25 / 50 / 75 % of the runtime).
- **No transcripts, no audio, no motion, no current view counts.** The view figures in the brief stay unverified.
- The ytpuller.com transcript article is blocked by this environment's network allowlist. An access request card was raised to the owner at the end of this run.

| ID | Channel, title (oEmbed) | What the three frames show |
|---|---|---|
| iFfrPSpYHaY | Blocko, "Slowpoke 🐢" | **Frame size:** characters fill 60–90 % of the frame; one is a full-body hero with a glowing countdown disc on his chest, so the rule's device is ON the body. **Places:** bright day suburb and a sidewalk run. **Patterns:** polka-dot pyjamas. **Captions:** one word at a time, white with a black outline, at about 70 % height. |
| tR_CZjmaN0k | Blocko, "Off Switch 🔌" | **Faces:** a close sleepy face, then a big angry face with a yellow "…EEY!" sound word behind it. **Clothes:** duck-print pyjamas. **Hair:** layered and textured. A green glow in a night bedroom. |
| kaN6pCDq7k8 | Blocko, "Early Bird ☀️" | **Clothes:** heart-pattern pyjamas, layered bun hair, green chicken prop. **Places:** a night rainy rooftop, an old man's porch. |
| VTJLSVSIfkQ | Gelo Stories, "In This Town Nobody Steps on the Ground… 😧" | **Look:** a softer, greener, Blender-like world; people on stilts, so the rule is visible with no sound; a mayor in a medal sash. **Captions:** "In this town" in the lower third, with a yellow-highlighted word ("My **back**"). |
| HwSX4fLgFJQ | OddlyBlox, "In This Town, the GIANT Only Moves in the DARK" | **Night:** a blue night with a lighthouse and a giant silhouette. **Creature:** a realistic, decayed giant figure, a deliberate style clash with the blocky kid. **Places:** a cosy quilted bedroom with a captain-hat kid. **Captions:** big words in the centre. |

What I take from these frames, as tendencies rather than measurements:
1. **Big characters:** hero characters are big and sharp in most frames, usually 1–2 people per frame.
2. **Rule on screen:** the rule's device is visible on the body or in the world: the chest countdown, the stilts, the giant.
3. **Clothes:** clothing is patterned (dots, ducks, hearts), not plain colour.
4. **Hair:** chunky and layered, with visible strands and colour variation.
5. **Captions:** white Bold with a black outline, 1 word or a few, at 60–75 % height, with one highlighted word.
6. **Night:** night scenes stay readable (blue fill, warm practical lights) and are not crushed black.

## 2. Skills and repos
| Source | Revision | Licence | Verdict |
|---|---|---|---|
| viewgum/in-this-town-story-skill | 010d5ba4 (2026-12-23) | CC BY 4.0 | **Installed** at `.claude/skills/in-this-town-story` (SKILL, beats, twists, music, examples, `check.mjs`). Reviewed: `check.mjs` imports only `node:fs`, makes no network calls and runs no processes. Used to test the rule, lay out the beats, run the script checker and set the pace (264 wpm). |
| playlikemen/roblox-reels-skill | fd5397d9 (unchanged since the earlier pin) | MIT | Already installed. `viral_patterns.md` was re-read; the applied points are in section 3. |
| Stupi9/snx-style-skills | affe29e4 (unchanged) | MIT | Already installed; camera rules applied (constant motion, cuts on the word). |
| CocajolaOffical/town-story-engine | 709befbd (2026-11-27) | MIT code | **Not integrated.** **Avatars:** they are built from real Roblox catalogue items fetched through Roblox APIs (`build_avatar.py`, plus `assets/cache/*.bin`, 256 cached asset blobs), which conflicts with our rule against extracting Marketplace assets. **Running it:** it is designed for a local PC. Its 12 + 25 generated face PNGs are its own MIT work, but our faces are already done. |
| Kapwing article (Dec 23, 2026) | n/a | n/a | **Read.** Describes the same three routes: code-animated (Roblox Reels), Roblox Studio MCP, and AI video generators. It names nothing new to install. |
| Version Six "Animated Shorts Kit V3" | n/a | n/a | **Not obtained.** **Description link:** the video description holding the official link sits behind the same consent wall. **Search:** a web search found no official listing, and itch.io returns 403 to this container. **What the owner can do:** send me the kit's download link, or the zip, as with SoftGB. I will check its licence before using anything. |

## 3. What changed in our production because of this
1. **Rule device on screen:** the rule's device sits on screen in frame 0. EP02's green streetlight counter reads "2" next to the lone hero, so it works without sound.
2. **Story beats:** the story was built on the 11 measured beats and checked with `check.mjs` (0 FAIL).
3. **Places:** few places revisited: one street, re-used from four angles in the first 10 s.
4. **Life in the town:** two or more people in shot (Mom walking home, Mr. Pell frozen), houses on both sides, parked cars.
5. **Captions:** 1–3 words, white with a black outline, colour on key words, kept out of the right-hand 230 px button column.
6. **Pace:** the narration was measured at 3.74 words/s overall and 4.16 words/s while speaking, inside the brief's 3.5–4.7.

## 4. Analytics (Phase 13): not done in this run
The 2,000 → 100 view decline needs authorised retention data. That means YouTube Studio's "viewed vs swiped away" and Instagram's watch time per reel. The current connectors show views and likes only; I have not pulled new numbers in this run and invent none.
