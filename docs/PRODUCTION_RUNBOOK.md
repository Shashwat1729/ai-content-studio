# Production runbook

`P=studio_kit/.venv/bin/python` (first time on a machine: `./scripts/setup.sh`)
Load the `explainer-short` skill (.claude/skills/explainer-short) first: style, method and lessons live there.

1. **Trends.** `curl -s 'https://trends.google.com/trending/rss?geo=IN'`, web search for science and news, the
   backlog in `research/trend_research/`. Never invent a trend; if nothing fits, go evergreen.
2. **Pick.** `$P pipeline/studio.py history` and `studio.py search WORD`; judge *meaning*, not titles.
   Body and everyday-mechanism questions work best. **Politics: avoid; never more than one a day** (category
   `politics`, enforced). News needs a dated primary source, and both sides where they differ.
3. **Research.** Open the sources. Each claim gets a `{claim, url}` entry; say how sure each one is in the brief.
4. **Write the spec** in `specs/` (copy the latest). 10-12 lines, 35-50 s, each with `hi`, `en`, `visual`, `sfx`.
   Add `voice`, `sources`, `search_phrase.{hi,en}` (what a person types to find this), `youtube.{hi,en}`, `instagram.{hi,en}`,
   `thumbnail.{t,hi,en}`. Titles <= 8 words, one emoji at the end; description and caption open with the search phrase
   (`docs/AUDIENCE_AND_SEO.md`).
   `say_hi` / `say_en` override what is read aloud when the written form is mispronounced.
5. **Claim:** `$P pipeline/build.py new specs/NAME.json` (prints the folder; refuses likely repeats).
6. **Review the script** with a subagent using `agents/script-reviewer.md`. Fix must-fix items.
7. **Voice:** `$P pipeline/build.py voice DIR`. Rebalance any line it flags as uneven.
8. **Scenes:** write `DIR/assets/scene.py` (`build(timeline) -> update(t)`), one shot function per line.
9. **Contact sheet:** `$P pipeline/build.py sheet DIR` and *look at it*; `stills DIR t,t` to zoom in.
   Check: subject whole and above the captions, no holes or cut edges, nothing floating, every line visibly shown.
10. **Render:** `$P pipeline/build.py render DIR` in the background (about 1 minute per second of video).
    An interrupted render resumes; an unchanged picture is reused.
11. **Look at both finished MP4s**: extract frames and inspect captions and picture.
12. **Critic and improvement loop** as described in the skill.
13. **Write** `DIR/research/brief.md` and `DIR/review.json` (keys in `pipeline/validate.py`; add `not_verified`).
14. **Validate:** `$P pipeline/validate.py DIR`. Fix only the failed part and re-run.
15. Update state files; write the daily report; `studio.py export`.
16. After publishing (a human step), add the results to `research/performance_log.md`.
