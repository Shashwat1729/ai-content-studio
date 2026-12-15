# Quality standards

**Automatic (validate.py), for the Hindi and the English video each:** all deliverables present; 1080x1920 H.264 yuv420p + AAC; 20-90 s; every frame decodes;
no black frames; no still longer than 1.5 s; -16.5 to -12 LUFS, peak <= -0.5 dB, no 1.2 s silence; SRT ordered,
<= 2 lines of <= 42 chars; speech-to-text similarity >= 0.75 on average and >= 0.6 for every line; platform limits; **title shape, search phrase, hashtags and language signal per language (`pipeline/seo.py`)**; sources on at least 2 different pages.

**Reviewed by Claude (review.json, each needs a note):** facts, originality, hook_and_story, hindi_language,
english_language, translation, visual_quality, scene_consistency, metadata_accuracy.

**Human only (list under not_verified until someone does it):** listening to narration and sound, watching at
full speed on a phone.

Quality beats the daily count.

## Craft rubric (scored 0-10 by a fresh reviewer who did not make the video; see agents/quality-critic.md)
| Axis | 5 looks like | 9 looks like (hold it next to the reference channel) |
|---|---|---|
| Visuals | flat primitives, clay-like surfaces | lifelike materials, depth, considered light; nothing reads as placeholder |
| Character / subject | mannequin, static | the body or object is believable and visibly reacts to what is said |
| Motion | slow drift around one object | visible cause and effect in every shot, camera with intent, no dead second |
| Pacing | evenly spaced, long | 35-50 s, something new or changing every few seconds, one continuous thread |
| Hook | states the topic | first second is already inside the strange thing; a question the viewer must close |
| Script (both languages) | textbook sentences | how a sharp friend talks; twist and payoff that loops to the hook |
| Text on screen | long subtitles, collisions | 1-3 words timed to speech, never over the subject |
| Audio* | generic bed | effects tied to visible events, speech always clear |
| Thumbnail | random frame | readable at thumbnail size, one subject, curiosity |
| Metadata | generic | specific, honest, different per platform and language |
| Code | scripts that happen to work | tested, documented, no dead or duplicated logic |

*A reviewer cannot hear. Audio is scored on measurements and design, and stays "not verified by ear".
Target: every axis 9. Report the reviewer's numbers as given; never round up.
