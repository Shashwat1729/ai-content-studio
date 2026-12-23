# Changelog
## 2026-12-15: video 2, second cut
- Shots now span several lines on one hand instead of one set per line; wrinkles form on screen; per-finger
  wrinkling shows the nerve-damage result; the marble test is shown as a two-finger lift, as it was done.
- Captions: groups no longer end on function words or start a group with a Hindi postposition; larger text.
- Added a drip sound; removed blender/proto_hand.py; glass surfaces render without depth-of-field smear.

## 2026-12-15
- Built the studio: pinned skill, adapted engine, Hindi voice, sound design, subtitles, history DB, validator, docs.
- v2 engine and video 1: original character, sky objects and places; Hindi words on their spoken beat; composed
  cover; more sound effects and voice processing; freeze check ignores film grain; speech check reads the final mix.
- Fixed: solid black blocks (NaN from `pow` of a negative in the trail, sky and altitude shaders); thumbnail crash;
  stale render when a scene is edited mid-render or narration lines change without a new voice step; audio mix
  overrun for a twist on the last line; history now records the topic and hook actually produced.
- Added `research/topic_backlog.md`.
- v3: Blender pipeline (studio look, person, macro hand with geometric wrinkles, cutaway, x-ray, tyre), Hindi and
  English audio, captions, metadata and thumbnails; per-language validation; `studio.py search`; politics cap;
  setup script and requirements.txt rewritten; old engine removed.
- Video 2, third cut: weakest shot removed; wrinkles form from smooth; a second nerve stays live when the first
  breaks; loops to its opening. `build.py preview` and a held-stretch check in validate.py. Clear water drops.
- validate.py refuses finals that no longer match the script or scene.
- Video 3 (pressure cooker): lathed cutaway (`props.Section`, `geometry.lathe`), soft steam (`props.puff`),
  synthesised whistle.
- validate.py: narration checked line by line; sources counted by distinct page. Captions under 0.4 s merge.
- Video 3 second cut: question hook and a researched script (`research/script_craft.md`), hard cut instead of the
  slit-opening cutaway, eased lid that drops on "lock the lid", pressure bar and fading readout on the camera, steam
  plume over the open pot, varied dal, cone flames. Critic: 5.5-7 on all axes (was 5-6).
- Hindi voice: Piper `pratham` (user's pick). `voice.py` supports Kokoro, Piper and edge-tts; setup.sh downloads and
  hash-checks the Piper voices. Piper models are cached per run. README written.
- Zack D. Films deep study (192 titles, 90 Shorts' metadata, frame studies) and the audience/SEO strategy; new
  `pipeline/seo.py` (title shape, search phrase, hashtags, language signal) enforced in validate.py as `hi_seo` / `en_seo`.
- `blender/lib/sets.py` kitchen set with depth of field; applied to video 3. HUD placed at the focus distance.
- Video 3 third/fourth cut: held-open hook, lid on cue, readout reaches 120 with a pop, second angle in 5-11 s.
  Video 2: question hook, 35 s, Piper voice, search-phrase metadata.
- Repo description and topics set (private).

## 2026-12-23
- Repository prepared for public release: added MIT `LICENSE`, two worked examples in the README (script excerpt and a real
  `status`/`search`/`validate` session), licence and third-party terms section (edge-tts is unofficial and optional).
- Pre-public scan: no email, keys, tokens or local paths in tracked files; no media, models or tools tracked. Tests: 31 pass.
