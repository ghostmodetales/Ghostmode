# Research log

## 2026-12-29: what the platforms reward (public sources, vendor claims treated as directional)
- Instagram Reels ranking: watch time and completion first, then **sends per reach** (DM shares), then likes per reach. Sends matter most for reaching non-followers. Instagram tests a reel on a small pool and expands only if watch time and sends are strong.
  Sources: Sprout Social, SocialPilot, Search Engine Journal (Mosseri's Jan 2025 remarks).
- **Trial Reels** (Meta, Dec 2024): shown to non-followers only, off the grid; promote later if it performs. Compare trials to trials. Third-party guides: requires 200+ followers on professional accounts (we have 67, so expect a refusal).
- Shorts: story-driven horror performs best at 30-50 s; retention drops past ~50 s. A strong hook in the first 2 s; animated captions are near-universal. Never end with "watch the full video".
- Our own data (performance.csv): every Ghostmode IG reel since 12-24 is capped at ~140-200 views regardless of format or retention, with **0 shares**. YouTube gives the same content 830-1,240 views. Conclusion: IG distribution is the bottleneck (check Account Status), and our videos lack a reason to send them.

## 2026-12-29: Account Status
- The owner checked Instagram Account Status: no restriction shown. So the ~140-200 view cap is not a penalty. The likely cause is the reels' signals: viewers watch (skip 31-42%, 8-15 s average) but nobody sends them, so Instagram stops widening the test pool. Focus: sends.

## 2026-12-29 05:20 UTC: Phase 1 niche scan (140 animated ghost / horror-comedy Shorts)
**Method.** Six YouTube Shorts search-result pages fetched from YouTube's public search page (queries: ghost animation funny, horror comedy animation, animated ghost roommate, cartoon ghost 3am, funny animation sleepwalking, ghost cartoon short animation 2026). For every Short the page shows title, view count (rounded) and age. Full list: `data/research_shorts_2026-12-29.tsv` (views, age, id, page, title). One row that may be our own Short was removed.
**Not yet collected (API quota exhausted on 2026-12-29 until ~08:00 UTC; never worked around):** exact views, upload dates, likes/comments, durations, channel subscriber counts. Thumbnails/frames could not be fetched (host `i.ytimg.com` not allowed in this cloud environment), so **no visual analysis of competitors yet**. Everything below is from titles + public view counts only.

### VERIFIED (counted from the public data)
- 100 of the 140 are ≤ 31 days old. **Median views of those 100: 762.** Most niche Shorts get hundreds of views; a few break out. Same bimodal shape as our own IG data (see decline-analysis.md).
- Title patterns among the 100 recent Shorts (median views; n is small, read as signals, not laws):
  - "roommate" in the title: n=20, median **176** (crowded premise, weakest group).
  - "3 AM/3AM": n=21, median **659** (below the niche median; matches our "3 AM. A ghost is X" fatigue).
  - First-person "My…/I'm…": n=16, median **259**.
  - Third-person action ("He…/She…/Dad…"): n=7, median **2,000**. "The Ghost/This Monster + verb": n=11, median **1,200**.
  - Concrete oddity/number ("He Has 10 Toes. It Counted 11", "Rule #5: Never Fix the Light at Night"): n=2, median 46,300.
- Fastest recent (views/day): rR9CCAYpFb8 *Chudail Ya Hair Dryer?* 252k in 1 day; H6UYILr1VL0 *The Tinny Ghost* 300k/4 d; I39cE_ypR8Y *He Has 10 Toes. It Counted 11* 91k/2 d; BDdpj-J59Rg *This Monster Picked the Wrong Kid to Copy* 28k/23 h; 5smyOj03HcU *When a Courier Chases a Ghost for 5 Stars* 54k/7 d; j9cJV7OLxOQ *Ghost Scares Deaf People* 41k/6 d; C3PMSmpwIx4 *The Ghost STOLE My Pizza!* 34k/11 d.
- Premises already in the niche that overlap ours (we did not watch them; our scripts were written independently, but we must keep our execution distinct): ghost roommates (several), "My Ghost Can't Compete With My Phone", a ghost scared off by a vacuum (bBKw58YqZ9Q, 1k/18 h), a ghost stealing food (pizza), sleepwalking.

### ASSUMPTIONS (to test, not facts)
- The top performers share a **subversion**: the scary thing meets an ordinary counter (hair dryer, delivery rating, a deaf victim, the wrong kid). This fits our best twists (ghost wins / kid is the culprit).
- Third-person, specific, slightly absurd titles ("He Kicked The Ghost Out") beat first-person "My ghost…" titles. Small n, and correlated with channel size we cannot see yet.
- "Ghost roommate" as a **title** is saturated; as a series it can still work if the hook line names the specific absurd event instead of the premise.
- Channel size is unknown, so none of the above controls for it. Re-check with subscriber counts after the API resets.

### What this changes for us
1. Hook titles: lead with the specific event in third person ("HE VACUUMED UP THE GHOST", "THE GHOST ATE HIS BIRTHDAY CAKE"), not "My ghost roommate…" or "3 AM…".
2. Prefer subversion endings (threat flipped by something ordinary).
3. Run the next IG/YT test on title wording only (one variable), using the 3 demos once the owner approves them.

### Frame-0 look of the 12 fastest-growing recent Shorts (thumbnails viewed after i.ytimg.com was allowed, 05:30 UTC)
VERIFIED (what is visible in frame 0):
- 10 of 12 use a 3D / AI-render look (soft global light, depth of field); 1 is clay-style, 1 is a stick-figure meme. Flat 2D vector (our style) is absent from this top group.
- Only 2 of 12 put text on frame 0 ("RULE #5 NEVER FIX THE LIGHT AT NIGHT", "POV: Ghost scares deaf people!"). The rest rely on the image alone.
- 9 of 12 show a character's face large in the frame; in 3 the threat and the unaware victim are both in frame 0 (the monster behind the commuter, the ghost next to the kid in an elevator).
- Cinematic lighting in almost all: one warm practical light (lamp, moon, neon) against a dark or cool background.
ASSUMPTIONS:
- A 3D look may be part of why these spread, but these channels' size is unknown. We keep our 2D brand (owner rule) and compete on lighting, depth (foreground, vignette, rim light) and expressive acting instead.
- Frame 0 with "threat + unaware victim in one picture" is a strong hook pattern; our Ghost Problems #1 frame 0 already does this (ghost being sucked in while the kid bops).

## 2026-12-29 (owner: "content is becoming formulaic") — animated comedy + horror Shorts research
- Viral Shorts use a format the viewer recognises in the first second and show the payoff (or the action) on frame 1; hooks of 5-10 words. Relatable comedy spreads because viewers send it to a friend who "is like that" (the share = the main signal). (zebracat, vidIQ, fluxnote, AIR Media-Tech, 2026)
- Horror-comedy punchlines work as the third beat of a joke: framing -> telling -> punchline; the last beat must re-contextualise the setup; use the power of three (Pixar gag writing via Blender Studio); cut everything not needed (LitReactor "The horror punchline", No Film School 1-minute horror, Toon Boom / Andy Coyle: lighting sets the tone).
- Cartoon timing tools seen on GitHub: denerfernandes animeStudio (deterministic SVG cartoon engine: smears on fast moves, characters on twos, line boil), Pose Animator, Stretchy Studio, Synfig, OpenToonz. We did NOT adopt a new engine (ours works); we re-implemented smears + impact frames + double takes in lib/motion.js.
Applied: five distinct formats (CLAUDE.md), rule-of-three in Ghost Roommate EP2, body-gag escalation + fourth-wall ending in Ghost Problems #2, suspense -> double reversal in Tiny Horrors #1.
