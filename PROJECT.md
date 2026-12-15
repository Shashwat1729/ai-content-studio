# auto-video

A Claude Code operated studio for vertical 3D explainer Shorts (YouTube Shorts, Instagram Reels). Every video is
made twice from one picture: Hindi voice and captions, and English voice and captions. Audience: India first.

```
CLAUDE.md PROJECT.md STATE.md NEXT_ACTIONS.md PRODUCTION_HISTORY.md RESEARCH_INDEX.md DECISIONS.md
CHANGELOG.md QUALITY_STANDARDS.md
.claude/skills/explainer-short/   the house style, lessons learned, review scores
pipeline/    studio.py (history, search), build.py, voice.py, audio.py, subtitles.py, validate.py
blender/     render.py and lib/ (studio look, person, hand, props)
specs/       one JSON per video idea: script, sources, metadata
database/    history.db (source of truth), schema.sql
research/    reference analysis, skill audit, trend research
agents/      subagent briefs          docs/ runbook      tests/
output/      YYYY-MM-DD/video_NN/
assets/ tools/ models/ studio_kit/    downloaded and re-creatable (scripts/setup.sh); not in git
```
Tools: Blender 5.2 + MPFB2 (MakeHuman CC0 assets), Kokoro TTS, faster-whisper (QA only), ffmpeg. No paid services,
no local language models. Run tests: `studio_kit/.venv/bin/python -m unittest discover -s tests`
