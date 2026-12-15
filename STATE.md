# State
**Updated:** 2026-12-15, after the Zack D deep study, the audience/SEO strategy, the kitchen set and the videos' third cuts.

## The user's requirements (they override the original spec where they differ)
1. Every video in **both Hindi and English** (script and voice; captions match the voice).
2. Look **like Zack D. Films**, not realistic. Use or build a **self-improving skill** and perfect it.
3. Ideas may include news; politics **at most once a day, preferably none**.
4. Proper, **searchable history**.
5. End to end until excellent; then code cleanup and a **private GitHub repo** `ai-content-studio` (authorised).
Standing /goal: polish until a real 9/10. **Not reached: independent scores are 5-7.**

## Strategy (see docs/AUDIENCE_AND_SEO.md and research/zack_d_deep_study.md)
Hindi-first India audience on phones; English cut separately; 35 s median target; a place behind the subject (sets.py);
question hook; search_phrase per language; fixed daily slots; results to be logged in research/performance_log.md.
Nothing has been published, so none of it is proven.

## Where things stand
- Pipeline: Blender (EEVEE); voices: Hindi Piper `pratham` (chosen by the user from samples; MadhurNeural was the other pick), English Kokoro `am_michael`; one picture per video, captions burned per language. Three TTS engines are supported (`pipeline/voice.py`).
- Video 2 (finger wrinkles) and video 3 (pressure cooker): rendered, `in_progress` (both fail visual_quality and
  hook_and_story). Video 1 superseded. No video is completed.
- Scores: video 3 cut 2 got 5.5-7 on every axis (scores.md); video 2 is still at 5-6. Primitives plateau around 6. Next step is a capability test, not another topic.
- Git repo: pushed to the private repo `ai-content-studio` (Shashwat1729).
