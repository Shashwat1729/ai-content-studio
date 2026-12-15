# Decisions

2026-12-15
- **Root is `auto-video/`** (the spec's `AI_Content_Studio` tree lives directly inside it).
- **Skill:** zach-d-films, pinned and vendored, extended through an adapter. It is free and offline, at the price of
  hand-written scenes per video. See research/video_generation_skill_audit.md.
- **Voice:** Kokoro `hm_omega`, speed 1.15+. All four Hindi voices and macOS Lekha transcribed back at 0.83-0.88
  similarity; hm_omega scored highest. Chosen on that proxy, not by ear. Apple voice licensing for monetised video
  is also unclear.
- **Speech models are not LLMs:** Kokoro (TTS) and Whisper small (QA only) run locally. Approved by the user.
- **ffmpeg from the imageio-ffmpeg wheel**, not Homebrew (would have compiled from source here).
- **One master MP4 copied for both platforms**; subtitle position clears both apps' UI. Metadata differs.
- **No git repository yet.** Ask the user before creating commits.
- **Upstream mannequin and props dropped** for an original rig and set library (upstream renderer approach and
  `anim.js` kept). The first review scored character and text on screen 2-3 out of 10.
- **Hindi key words on screen, English subtitles below:** readable with sound off for the target audience.
- **Direction change (user feedback + primary research):** stop polishing the code-primitive look. Replace the
  "new picture every 2.5-3 s" rule from secondary blogs with the observed grammar: one subject, one continuous
  process, camera push-ins and cutaways.
- **User decisions (2026-12-15):** Zack D. style semi-realistic 3D. Blender plus CC0 assets that need no account
  (Poly Haven, MPFB) approved. Hindi video has Hindi captions, English video has English captions. Private GitHub
  repo `ai-content-studio` when finished.
- **Blender replaces three.js** (MPFB2 people, EEVEE). A prototype showed lifelike skin and real wrinkle geometry
  that the code-primitive engine could not. The upstream skill and old engine were removed (copy in backups/).
- **One picture, two languages:** beats take the longer narration; captions are burned per language with libass.
  `voice --keep` fits reworded narration into an already rendered picture.
- **Politics** is its own category, at most one per date, enforced in `studio.claim`.
- **Own style skill** (`.claude/skills/explainer-short`): a lesson is recorded only after a before/after proves it.

## 2026-12-15: shots span lines, one subject
One set per narration line read as a slideshow (independent critic, cut 1). A video is now 4-6 continuous
camera moves on the same object. Cost: shots are no longer independent, so a script change can move timing.


## 2026-12-15: Hindi voice is Piper `hi_IN-pratham-medium`
The user listened to the Kokoro voices (the first six samples) and the five new ones (Microsoft Swara and Madhur through
edge-tts, Piper Priyamvada, Pratham, Rohan) and picked Piper Pratham and MadhurNeural as better than all six earlier
ones. Default: Pratham, because it runs offline and renders identically every time; Madhur needs internet while
rendering. Switching is one line (`voice.hi.name` = `hi-IN-MadhurNeural`). English stays Kokoro `am_michael`.
The user lifted the earlier "no new engines" answer, so `edge-tts` and `piper-tts` are now in requirements.txt and the
Piper models (about 63 MB each, hash-checked) in scripts/setup.sh. All free, no accounts, no API keys.

## 2026-12-15: strategy from the study
Adopted: a set behind every subject, four formats with mechanism the majority, 30-40 s, titles of at most 8 words with one
emoji and a separate search phrase, Hindi and English as separate uploads, three fixed daily slots to be tested.
Rejected: copying the reference's empty descriptions (it is established; a new channel is not), mixing Hindi and English in
one title, multi-audio-track upload (needs advanced-feature access and a pipeline change; noted as a later option).
