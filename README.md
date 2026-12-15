# AI Content Studio (auto-video)

A studio for vertical 3D explainer Shorts, run end to end by [Claude Code](https://claude.com/claude-code):
it researches a topic, writes the script, animates it in Blender, voices it in **Hindi and English**, burns the
captions, checks the result and keeps a searchable history. Target platforms are YouTube Shorts and Instagram
Reels, audience India first.

Everything runs on one Mac with free tools. There are no paid services, no API keys and no language models on
the machine: Claude Code is the researcher, writer, animator and reviewer, and ordinary code does the rest
(files, database, rendering, audio mixing, validation).

> **Honest status.** The pipeline works end to end and is tested, but the videos it has made so far score about
> 5-6 out of 10 with independent reviewers, not the 9 it is aiming for. No video is marked *completed* yet. See
> [STATE.md](STATE.md) for where things stand and [`.claude/skills/explainer-short/scores.md`](.claude/skills/explainer-short/scores.md)
> for every score as it was given.

## Who it is for, and how it is found

Primary audience: **Hindi-first viewers in India on phones** (YouTube Shorts reaches 650 M+ monthly logged-in viewers there,
per Google), with the English cut for English-comfortable Indians. Each video is published as two separate uploads, one per
language, so each carries a clean language signal. The reference channel (Zack D. Films, 30 M subscribers) was studied in depth
(`research/zack_d_deep_study.md`: 192 titles, metadata of 90 Shorts, frame studies), and the strategy built from it, with every
claim graded as measured, official or merely claimed, is in [docs/AUDIENCE_AND_SEO.md](docs/AUDIENCE_AND_SEO.md). Headlines:
median 35 s, a place and a person rather than a void, one question hook, titles of 6 words with one emoji, fixed daily slots,
and a `search_phrase` per language that opens the description and caption. `pipeline/seo.py` enforces the metadata rules.
Nothing has been published yet, so none of it is proven on a real channel: [research/performance_log.md](research/performance_log.md)
is where results go.

## What one video produces

For each video, in `output/YYYY-MM-DD/video_NN/` (never overwritten):

| | |
|---|---|
| `final/` | 1080x1920 H.264/AAC MP4 per language and platform, plus a thumbnail per language |
| `subtitles/` | SRT per language (the captions are also burned in) |
| `script/` | the narration in Hindi and in English |
| `metadata/` | YouTube title, description, tags, hashtags, pinned comment and Instagram caption, in both languages |
| `research/` | the research brief and the list of sources behind every claim |
| `prompts/` | the scene plan, line by line |
| `assets/` | `scene.py` (the animation as code), the beat timeline, audio, contact sheet |
| `video.json` | the single source of truth: script, sources, metadata, voices, thumbnail |
| `production_report.json` | every automatic check and every review note, plus what nobody has verified yet |

The picture is rendered once and shared by both languages. Each line lasts as long as its longer narration, and
the captions and voice are added per language.

## How it works

```
 research ──► specs/NAME.json ──► build.py new ──► build.py voice ──► scene.py (Blender) ──► build.py render ──► validate.py
 (web, trends)  script, sources    claim a slot     both narrations     one picture            both languages        checks + review
                                   (rejects repeats) + beat timing      for both languages     mixed, captioned      → status
```

1. **Research and script.** Claims need a source URL. The script starts with a question, builds one steady
   thread and ends by answering the hook. Style rules and lessons are in
   [`.claude/skills/explainer-short/`](.claude/skills/explainer-short/SKILL.md).
2. **History.** `database/history.db` records every video; `build.py new` refuses likely repeats and allows at
   most one political video a day.
3. **Voice.** Three free engines, picked by the voice name in `video.json` (see below).
4. **Picture.** The scene is a pure function of time written in Python for Blender (EEVEE). Shared parts live
   in `blender/lib/`: studio look, a lathe that cuts solids open, soft steam, a human hand and so on.
5. **Render and mix.** ffmpeg joins picture, voice and a synthesised sound design (no samples, so nothing to
   license) and burns captions with libass.
6. **Validate.** `pipeline/validate.py` runs the automatic checks and reads `review.json`. Only it can mark a
   video `completed`.

## Setup

Needs macOS on Apple Silicon, [uv](https://docs.astral.sh/uv/), and about 3 GB of disk.

```bash
./scripts/setup.sh
```

This creates the Python environment, downloads Blender 5.2 and the MPFB2 add-on, the Kokoro and Piper voice
models and the CC0 MakeHuman assets (all hash-checked where a hash is published) and touches nothing outside
the folder. Run the tests:

```bash
studio_kit/.venv/bin/python -m unittest discover -s tests
```

## Making a video

`P=studio_kit/.venv/bin/python`. The full procedure is [docs/PRODUCTION_RUNBOOK.md](docs/PRODUCTION_RUNBOOK.md).

```bash
$P pipeline/studio.py status                   # what exists today, what is unfinished
$P pipeline/build.py new specs/NAME.json       # claim the next slot
$P pipeline/build.py voice DIR                 # narrations and beat timing
$P pipeline/build.py sheet DIR                 # two stills per line: look at them
$P pipeline/build.py preview DIR               # half-size silent film in minutes, reports held stretches
$P pipeline/build.py render DIR                # about a minute per second of video
$P pipeline/validate.py DIR                    # checks, review, status
$P pipeline/studio.py search WORD              # find any past video, Hindi or English
```

With Claude Code, open the folder and say *"Continue content production"*; [CLAUDE.md](CLAUDE.md) holds the
operating rules.

### Choosing voices

In `video.json`, `voice.hi` and `voice.en` take `{"name": ..., "speed": ...}`:

| Name | Engine | Notes |
|---|---|---|
| `am_michael`, `hf_alpha`, `hm_omega`, ... | Kokoro, local | English default |
| `piper:hi_IN-pratham-medium` | Piper, local | Hindi default (chosen by listening); also `priyamvada`, `rohan` |
| `hi-IN-MadhurNeural`, `hi-IN-SwaraNeural` | Microsoft neural voices via `edge-tts` | needs internet when rendering |

Voice quality can only be judged by ear. The automatic check is a speech-to-text round trip, line by line.

## Quality gates

- **Automatic** ([QUALITY_STANDARDS.md](QUALITY_STANDARDS.md)): resolution and codecs, length, no black or frozen
  frames, no stretch where the picture barely moves, loudness and peak, captions, narration recognised line by
  line, platform limits, sources on at least two different pages, finals rendered from the current script and scene.
- **Discovery metadata** (`pipeline/seo.py`): title of at most 8 words with one trailing emoji, a `search_phrase` that opens the
  description and the Instagram caption, `#Shorts` plus 2-5 hashtags, at least 3 tags, Devanagari for Hindi only.
- **Reviewed by Claude** (`review.json`, each with a note): facts, originality, hook and story, Hindi, English,
  translation, visual quality, scene consistency, metadata accuracy.
- **Independent critic**: a fresh agent scores eleven axes from 0 to 10 ([agents/quality-critic.md](agents/quality-critic.md)).
- **Human only**: listening to the audio and watching on a phone. Until someone does, the report lists them as
  *not verified*.

## Layout

```
pipeline/    studio.py (history, search), build.py, voice.py, audio.py, subtitles.py, validate.py
blender/     render.py and lib/ (studio, sets, person, hand, props, materials, geometry)
specs/       one JSON per video idea
database/    schema.sql (history.db is created and exported by the pipeline)
output/      one folder per video
research/    reference-channel studies, topic backlog, script craft notes, performance log
agents/      briefs for the reviewer subagents
docs/        runbook, audience and SEO strategy, code review record
tests/       unit tests for everything that does not need Blender
scripts/     setup.sh
```

Downloaded or re-creatable and therefore not in git: `tools/`, `models/`, `assets/`, `studio_kit/.venv/`,
rendered media.

## Known limits

- Scenes built from simple shapes plateau around 6 out of 10 for visuals. A kitchen set with depth of field was added for
  the pressure cooker; still missing: a person in the hook shot, volumetric steam, richer food and flame geometry.
- The reference channel's strategy is measured from outside; its real analytics are not available, and our own results do not
  exist until videos are published and logged.
- Audio is never heard by the author. Hindi quality in particular needs a human listener.
- `scripts/setup.sh` has been run in pieces, not from an empty folder.
- Only `blender/lib/geometry.py` has unit tests; the rest of `blender/` needs Blender to run.

## Third-party software and data

Blender (GPL), MPFB2 (GPL) with MakeHuman system assets (CC0), Kokoro (model and `kokoro-onnx`), Piper and its
voice models, `edge-tts`, faster-whisper, ffmpeg through `imageio-ffmpeg`. Check each project's own licence
before redistributing anything. This repository grants no licence to its own code or content; it is private.
