---
name: explainer-short
description: Use when making, scripting, animating or improving a video in this repository - the house style (semi-realistic 3D explainer Shorts), the scene-building method, and the loop that makes the next video better than the last.
---

# Explainer Short: house style and method

The style target is the Zack D Films family of Shorts (evidence: `research/zack_d_films_analysis.md`).
Take the *grammar*, never their scripts, titles, characters or compositions.

**Before doing anything, read `lessons.md` next to this file.** It holds what has already been learned the hard way.

## Style bible
- **One subject, one continuous process.** Every shot is the same thing seen closer, inside, or changing.
- **Show the mechanism.** Cutaways, x-ray, a glowing path for a signal, exaggerated deformation. If a line cannot
  be shown, rewrite the line.
- **Lifelike, not photographic.** Real-looking skin and materials, soft studio light, shallow depth of field.
- **A place, not a void.** The reference Shorts are always somewhere (library, airport gate, lab) with the background blurred
  (`research/zack_d_deep_study.md`). Use a set from `blender/lib/sets.py` (`kitchen()` exists) and `studio.look(..., fstop=6)`;
  add a set the moment a topic needs a new place. Bare gradient only for an abstract subject. A person or hands belong in
  the hook shot when the topic allows.
- **Four formats, mechanism the majority:** mechanism ("How/Why ..."), what if, true person or animal story, and a concept
  taught through a small scenario (a boarding gate for the sunk-cost fallacy). Vary across a week.
- **Camera:** continuous arcs and push-ins, always moving a little, mostly pushing in. Subject sits above centre; captions own 75% height.
- **Captions:** one to three words, white, thin dark edge, no box, in the language being spoken.
- **Script:** starts with a question the viewer can answer wrongly, said over something already happening, then
  mechanism, "but...", payoff that answers the hook, and a last line that loops to the first frame. 30-40 s where the story allows (the reference median is 35 s),
  about eight lines, a new angle or change at least every 3 s. Written to be said (everyday Hindi words), not translated word for word.
  Details and sources: `research/script_craft.md`.
- **Honesty:** where evidence is disputed or small, the script says so.

- **Titles and metadata:** title <= 8 words in the video's language, one emoji at the end, How / Why / What if first; keep a
  `search_phrase` per language (what a person types) and open the description and Instagram caption with it.
  Rules and evidence: `docs/AUDIENCE_AND_SEO.md`; enforced by `pipeline/seo.py`.

## Method
1. Follow `docs/PRODUCTION_RUNBOOK.md`.
2. Scenes live in `OUTPUT/assets/scene.py`: `build(timeline) -> update(t)`, pure function of time.
   Shared pieces go in `blender/lib/` (studio, person, hand, props). Add a prop there the moment a second video
   could use it.
3. **A shot is a continuous camera move that spans several lines**, not one set per line. Plan 4-6 shots for a
   video. The process happens on screen on the same object (it wrinkles, breaks, narrows), and going "inside" means
   the same object in the same place, seen through. Each shot starts by declaring what is visible.
4. Before rendering, look at several consecutive moments of every shot (`build.py stills`), not one per line:
   is something visibly changing, does anything pass through anything, is the lower band clear for captions?

## The improvement loop (run after every video)
1. A fresh reviewer scores the finished video with `agents/quality-critic.md`, comparing with the reference look.
2. Add one row to `scores.md`: date, video, each axis as given.
3. For the lowest one or two axes, make one change, re-render **that shot only** (`build.py stills`), and compare
   before and after.
4. Only if the after picture is clearly better: write the lesson in `lessons.md` (what failed, what fixed it, how
   to apply it) and, when it is a general rule, move it into this file or into `blender/lib/`.
A lesson that was not proven by a before/after does not get written down.
