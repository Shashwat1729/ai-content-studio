# Zack D. Films: deep study (2026-12-15)

Second, much deeper pass; it replaces the "How they look" table in `zack_d_films_analysis.md` where they differ.
**Method:** read the channel's Shorts tab and the metadata of 90 Shorts through the page itself (title, length, views, upload time,
description, tags), measured 192 titles, then paused and stepped through frames of three Shorts on a phone-sized viewport (a
pantograph explainer, a sunk-cost story, earlier: stitches, splinters, gas pump). Sound was not heard. Captions are burned into
the picture, so scripts were not read as text. Nothing here is copied; the output is rules.
**Limits:** one snapshot (2026-11-26 to 2026-12-14), views depend on age so format comparisons are rough, and no analytics
access exists, so what drives their views is inferred from outside.

## Facts measured
| What | Finding (n = 90 metadata, 192 titles) |
|---|---|
| Channel | 30 M subscribers, 4.3 k videos |
| Cadence | **5 Shorts a day, every day** (4 on two days), at fixed Pacific-time slots: 05:30, 07:30, 10:30, 12:30-13:00, 14:30 |
| Views | median **6.1 M** per Short, range 1 M to 34 M. Even the weakest of 192 got 1 M |
| Length | median **35 s** (min 22, max 92). <=30 s 27%, 31-40 s 48%, 41-50 s 12%, >50 s 13% |
| Titles | average **6.2 words**, always **one emoji at the end** (thinking face 28%, 😮 17%, 😨 11%, 🤨 7%, 😱 6%) |
| Title openers | "How" 35%, "The" 17%, "Why" 9%, "He/She" 8%, "What" 2%; 6% carry a bracket label: (fiction), (parable), (fable), (murder mystery), (ask AI) |
| Description, tags | **empty on all 90.** No hashtags, no keywords, no pinned-link text. Category is the same arbitrary one for every Short |
| Engagement | pantograph Short 9.3 M views, 225 k likes (2.4%), 1,409 comments; sunk-cost Short 7.8 M, 356 k likes (4.6%), 4,597 comments |
| Search hook | the Shorts player shows a "Search '...'" chip with the topic's search phrase ("how a pantograph works", "sunk cost fallacy explained"). Topics are chosen so that such a phrase exists |

## What the channel is in 2026 (it is not only 3D mechanism explainers)
Four repeatable formats, all one idea per Short:
1. **Mechanism** ("How An Egg Survived A Blowtorch", "How A Man In The Middle Attack Works"): about half of all titles.
2. **What if** ("What If Humans Had Hummingbird Hearts" 34 M, the most viewed of the 192).
3. **True person or animal story** ("He Drove A Taxi To Find His Daughter", "She Catches Flags With Her Prosthetic Leg").
4. **Labelled fiction, fable or concept in a story** ("The Potter And The Mug (fable)" 31 M, "Why We Stay When We Should Leave": a
   man at an airport gate teaches the sunk-cost fallacy through a boarding story).
Topics come from body and medicine, everyday objects, odd history, safety, psychology. All are *answerable in 35 s*.

## What the pictures do (frame study)
- **A real place, always.** Period library with chandelier and curtains; an airport gate; a lab. Never a bare gradient in the
  examples studied. Depth of field blurs the background so the subject pops.
- **A person with a face** (middle-aged, expressive eyebrows and moustache, costume) **and hands** operating the object. The
  subject can be the object (pantograph) but a person is in shot for the hook.
- **Hook frame = a human face or a strong close-up**, caption already on screen at 0.4 s.
- **Story arc in pictures:** face (hook) -> the mechanism on a macro scale (arm, pen tip) -> extreme close-up of the working point
  -> payoff reveal (the finished silhouette). Cuts happen on a new angle of the *same* place, often every 2-4 s.
- **Abstract idea -> concrete scenario** (sunk cost = a boarding gate with a broken engine), cutting from the person to the
  thing that is wrong (engine close-up) and back.
- **Captions:** 2-3 words at about 70% height, bold white sans, thick dark outline, no box. Words change with the voice.
- **Finish:** a clean visual answer to the opening question; the loop is optional.
- The look is stylised semi-realistic 3D with soft light and slightly painterly textures, not clay primitives.

## What this studio is missing (ranked by effect)
1. **Place and character.** Ours is an object floating in a gradient void: no kitchen, no person. This is the single largest gap
   (critic: "no kitchen", subject 6, visuals 6.5). Needed: reusable **sets** (kitchen, room) with depth-of-field, and a **person**
   in the hook shot using the existing `blender/lib/person.py`.
2. **Formats.** We make one format. Add "what if", person-story and concept-in-a-scenario scripts to the backlog and the skill.
3. **Length and density.** Median 35 s with a new angle every 2-4 s; ours is 45 s with 5-6 s holds. Target 30-40 s.
4. **Titles built from a search phrase.** Short, front-loaded "How/Why/What", one emoji, and the plain-language search phrase
   behind it (what a person types) held as a separate field.
5. **Cadence discipline.** Fixed daily slots, same times. We make 0-3 a day with no schedule; document a posting calendar in IST.
6. **Measurement.** The channel's engagement benchmarks (likes 2-5% of views, comments 0.015-0.06%) give us targets; we have no
   tracking of our own results yet. Add a performance log that a human fills from Studio and Insights.
7. **Honest note on SEO.** The reference channel uses *no* description or tags and still reaches millions, because the feed (not
   search) does the distribution and the channel is established. A new channel cannot assume that: metadata is cheap insurance and
   feeds search, but retention and the hook decide the feed. Do both, and weight effort towards the picture and the first second.

## Rules adopted from this (also in `.claude/skills/explainer-short/SKILL.md`)
- A video has **a place**, a **person or hands**, and **the object**. No bare gradient unless the story is abstract.
- Mix four formats across a week; mechanism stays the majority.
- Title: <= 6 words in the language of the video, front-loaded How / Why / What If, one emoji; keep `search_phrase` separate.
- 30-40 s; a new camera angle or change at least every 3 s; captions 2-3 words at 70% height.
- No copying: no titles, wording, characters or compositions from the reference; only grammar and measured patterns.
