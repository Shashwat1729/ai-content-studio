# Code review, 2026-12-15 (Open Code Review, delegation mode, workspace)

Reviewable files: 34. Reviewed: 21. Skipped: 13. Coverage: 62%. Re-run before the push; found and fixed: Piper model was reloaded for every line (now cached). All source code was reviewed.

**Reviewed:** .gitignore; database/schema.sql; scripts/setup.sh; blender/render.py; blender/lib/{__init__, geometry,
hand, materials, person, props, studio}.py; pipeline/{audio, build, common, studio, subtitles, validate, voice}.py;
the scene.py of video_02 and video_03.

**Skipped (13), generated or retired data:** video.json, assets/timeline.json and production_report.json of the
three videos; video_02/review.json; both files in specs/ (copies of video.json); video_01/assets/scenes.js (scene
for the removed three.js engine, kept only as that video's record).

Markdown and tests are excluded by the tool's own rules; tests run separately (26 pass).

## Fixed
- validate.py passed finals that no longer matched video.json or scene.py: new `render_is_current`.
- validate.py skipped the motion check silently when the caption-free film was missing.
- setup.sh did not verify the voice model downloads: SHA-256 added.
- .gitignore `assets/` also hid output/**/assets/scene.py.
- Stale half-renders (assets/frames_*) were never removed.
- Dead code: unused scene classes, helpers, parameters and prototype script.
- validate.py counted two claims from one page as two sources.
- validate.py judged narration on the whole file, where the recogniser skips passages: now line by line.
- A caption could flash for under 0.4 s.
- props.Section.cut had an unused outline argument.

## Known, not fixed
- setup.sh: the MakeHuman archive has no checksum, and the script has not been run from scratch.
- voice.speak would raise on a fully silent clip.
- Caption text containing `{` would be read as ASS markup.
- Only blender/lib/geometry.py has tests; the rest of blender/ needs Blender to run.
