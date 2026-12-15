# Production report: 2026-12-15

**Completed: 0 of 3.** Videos 2 and 3 are rendered in both languages but not good enough to count.

## Video 2: why fingers wrinkle (in_progress)
- 34 s, 1080x1920, Hindi and English, captions, SRT, thumbnails, metadata, research brief.
- Automatic checks: all pass. Speech-to-text match: Hindi 0.89, English 1.00.
- Fails review: visual_quality, hook_and_story (see review.json).
- Independent critic, 0-10 (rows in .claude/skills/explainer-short/scores.md):

| Cut | Visuals | Subject | Motion | Pacing | Hook | Script | Text | Audio | Thumb | Metadata | Code |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 5 | 5 | 4 | 4 | 5 | 6 | 6 | 5 | 5 | 6 | 5 |
| 2 | 4 | 5 | 3 | 4 | 5 | 6 | 8 | 6 | 5 | 7 | 6 |
| 3 | 5 | 5 | 5 | 5 | 6 | 6 | 7 | 6 | 3 | 7 | 6 |

  The final render changed the proof shot, thumbnail and water drops after cut 3 was scored; it was not re-scored.
  Each score comes from a different fresh agent, so a one-point move can be noise.

## Video 3: why a pressure cooker whistles (in_progress)
- 41 s, Hindi and English. Automatic checks all pass; speech-to-text Hindi 0.90, English 0.96, every line >= 0.81.
- Fails review: visual_quality, hook_and_story.
- Independent critic (before the last fixes): visuals 5, subject 5, motion 5, pacing 5, hook 6, script 6, text 6,
  audio 5 (not heard), thumbnail 6, metadata 7, code 6.
- Fixed after that review, not re-scored: "boils later" wording, exaggerated weight lift, blown plug with no reset,
  missing whistle sound, sub-0.4 s captions, one source counted as four.
- Visually it has more in shot than video 2, but the critic's visuals score is the same: 5.

## Video 1: Geminids
Superseded (old three.js style).

## What stands between this and 9
Two subjects and six scored cuts have stayed at about 5 for visuals, subject and motion: scenes built from
simple shapes plateau there.
1. Water drops are now clear and refracting; they still do not flatten, merge or run naturally.
2. No fingertip cross-section: the mechanism is never shown from inside the skin.
3. The hand never does anything (grip, touch, react).
4. Nerves and vessels read as plain tubes.

## Not verified
Nothing was checked by ear or on a phone. scripts/setup.sh has not been run from scratch. Nothing was published.

## Update, video 3 second cut
- Question hook and rewritten script; Hindi voice Piper Pratham; animation fixes (hard cut, lid, readout, bar, flames).
- All automatic checks pass; status stays `in_progress`: hook_and_story and visual_quality fail honestly (critic 5.5-7).
- Not verified: listening, phone viewing, re-score after the last fixes. Videos completed today: 0 of 3.
