# auto-video: operating instructions

You (Claude Code) are the studio's researcher, writer, animator and QA. No other AI model does the thinking.
Memory lives in these files, not in chat history.

## Start of every session
Read `STATE.md`, `NEXT_ACTIONS.md`, then run:
```
studio_kit/.venv/bin/python pipeline/studio.py status
studio_kit/.venv/bin/python pipeline/studio.py history
```
Resume unfinished videos before starting new ones. Target: 3 completed videos per date; only `completed` counts.

## Commands the user may say
| Say | Do |
|---|---|
| Continue content production | Full loop in `docs/PRODUCTION_RUNBOOK.md` until today's target or a real blocker |
| Research trends | Runbook step 1 only; save to `research/trend_research/`; no videos |
| Generate one / three video(s) | Runbook, that many distinct videos |
| Improve the system | Audit weak points, research, change, **test**, record in CHANGELOG + DECISIONS |
| Audit production | History, category spread, failed checks, past reports |
| Improve the video style or skill | `.claude/skills/explainer-short/SKILL.md`, "The improvement loop" |
| Find a past video | `studio.py search WORD...` |

## Rules
- Never mark a video completed by hand. `pipeline/validate.py` does it, and needs an honest `review.json`.
- You cannot hear audio. Say so; never claim pronunciation or sound was checked by ear.
- No new paid services, no credits, no local LLMs. Ask before any new download or publishing anything.
- Never overwrite a finished video folder.
- Facts first: every claim needs a source in `video.json`.
- Original work only: no copying of reference channels' scripts, characters or compositions.

## End of every session
Update `STATE.md`, `NEXT_ACTIONS.md`, `CHANGELOG.md` (and `DECISIONS.md` if a choice was made), write
`output/DATE/daily_production_report.md`, run `studio.py export`.
