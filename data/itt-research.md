# "In this town" animated horror — research (2026-12-29)
Method (honest limits): YouTube Data API search (our own key, read-only, 300 units) for "in this town" stories published
after 2026-06-01, sorted by views + channel search for the six named creators; public view counts and durations read from
the public watch pages (2026-12-29 ~14:15 UTC). Transcripts were NOT available for free (YouTube bot-check; the only
transcript API found is paid, so not used). Visuals studied from public thumbnails + YouTube's auto-frames (25/50/75 %).
I cannot watch or listen to videos, so narration/pacing notes below are inferred from titles, frames and durations.
Raw data (key rows of the 86 read): `horror3d/itt/research/itt_videos.tsv`.

## Numbers (real public counts, n = 75 Shorts ≤ 180 s from the top results)
| Length | n | Median views |
|---|---|---|
| < 60 s | 8 | 7.36 M |
| 60–119 s | 20 | 6.66 M |
| **120–180 s** | **47** | **8.77 M** |
Median length of all 75: **137 s**; of the top 20: **149 s**. The niche's hits are long Shorts, not 20 s clips.
Named creators found: Blocko ("Every world has one rule"), OddlyBlox ("In This Town, the GIANT Only Moves in the DARK",
11.3 M, 144 s), Bellhollow (numbered multi-part stories), Kip Stories ("Never Tell It Your Name" 10.2 M 164 s; "When It
Waves, You Have to Wave Back" 4.6 M; "Never Let the Monsters Know You Can See Them" 5.2 M), ItsGuestCap ("touching the ground
is forbidden" 10.3 M 137 s; "Pencils and Erasers" 22.3 M), cannonanimates ("A Game Of Tag Is Deadly" 5.6 M 142 s).
Top overall: Gneef "Never Be Caught Awake At Night" 36.1 M (174 s), "The Knocker Copies Your Voice" 31.5 M (157 s);
Baseplate "Only Human" 20.1 M; Gelo Stories "Nobody Steps on the Ground" 17.6 M (118 s).

## Principles behind the appeal (what we adopt, never their stories/characters/footage)
1. **The title IS the rule.** "In this town, <one impossible rule>". Short, concrete, instantly imaginable (ground,
   name, darkness, waving, tag). The viewer knows the premise before frame 1.
2. **A rule + a price + a loophole.** The town has adapted (stilts, curfews, signs, a mayor), which world-builds in
   seconds and makes the twist land when the adaptation itself turns out to be the trap.
3. **Cute vs uncanny contrast.** Protagonists are chunky, cute, readable avatars with drawn expressive faces (big
   eyes, sweat drops); the entity is detailed, semi-realistic and wrong (rotting giant, grinning thin humanoid,
   porcelain doll head, shadow beast with glowing eyes). The contrast is the scare.
4. **Close-ups on faces** fill the vertical frame most of the time; wide shots only to show the town/rule.
5. **One-word-at-a-time captions**, big bold white with dark outline, lower-middle, key words coloured
   (names, the entity) — readable with sound off.
6. **First-person narration** ("I", "my dad", "me"), personal stakes: a family member is involved.
7. **Bright, saturated daytime town** for normal life; cold blue moonlight for the danger. Not murky.
8. **Multi-part / recurring** (Bellhollow numbers its parts; "Part 2" titles), plus compilations of 15–40 min.
9. Endings: a reversal that recontextualises the rule (the monster never attacked her; the protagonist was the
   anomaly), often bittersweet rather than gory.
Copyright/brand: we never use any game's name, logo, avatars, fonts or UI; our cast is an original design.

## Successful premises studied (principle only)
Everyone has an off switch · missing posters predict disappearances · a giant only moves in darkness · touching the ground
is forbidden · never tell an entity your name · a game of tag becomes deadly. Shared engine: a concrete everyday action
becomes lethal (stepping, naming, playing, turning off a light), so every viewer imagines breaking the rule themselves.

## Pacing study: Blocko / OddlyBlox / Kip Stories (2026-12-29 ~22:30 UTC, public metadata only)
**Method and honest limits:**
- The YouTube Data API daily quota was exhausted (HTTP 429/403), so no new API rows were taken.
- Public watch pages answered with a bot or consent page, so durations could not be read.
- I read the public Shorts tab of Blocko (channel UCpcoJ-TZg-dY14nfB8KPZYw): 48 titles with their view counts. Raw rows are in `horror3d/itt/research/blocko_shorts_2026-12-29.tsv`.
- The handles `@KipStories` and `@OddlyBlox` resolve to OTHER, small channels (the first is about 1–5 K views on "In This Town" / "Operation Glow Up" shorts), so they are not the creators studied. For those two, only the rows logged above are used: OddlyBlox "GIANT Only Moves in the DARK" 11.3 M / 144 s; Kip Stories "Never Tell It Your Name" 10.2 M / 164 s.
- **No video was watched or listened to.** Everything below comes from titles, view counts, durations and the 25/50/75 % auto-frames noted earlier.

**Blocko, 48 newest Shorts:**
- Median 4.8 M views.
- Top titles: Slowpoke 41 M, Off Switch 28 M, Fastpoke 24 M, Early Bird 22 M, Skip 16 M, Heads Up 15 M, Ten No's 15 M.
- Median of the newest 10 is only 0.57 M, against 6.9 M for the older 38. The rule-world format decays when it repeats a similar premise.

**Lessons we adopt (principles, never their stories):**
1. **The rule must be a single everyday verb or noun** (Off Switch, Skip, Early Bird, Ten No's). Our rules qualify: "photo after dark", "look for him", "reach the front". Titles stay ≤ 6 words in the "In this town, …" frame.
2. **A rule-world episode = rule (≤3 s) → demonstration on someone else → the price for the narrator → a loophole that backfires.** This is the same arc as rule → consequence → escalation → twist in the owner's brief.
3. **Freshness beats formula.** The newest Blocko shorts underperform its back catalogue. Every ITT episode needs a new entity and a new rule type: visual, verbal or counting. Never reuse a premise's mechanism twice in a row.
4. **Length:** the long-Short medians (137–164 s for the hits) support our 90–120 s EP01. Keep a visual change every 1.5–3 s across that whole length.
5. **No childish comedy.** The hits that do best in our niche (Kip / OddlyBlox / Gneef) are played straight: dread and an unresolved last image. Humour is kept to Boo's comfort, never jokes.
