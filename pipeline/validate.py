"""Technical and editorial gate. A video counts only if this marks it completed.

    validate.py DIR

Automatic checks run here. Judgement calls (facts, originality, visuals...) must be recorded by
Claude in DIR/review.json: {"facts": {"pass": true, "note": "..."}, ...}; missing or failed blocks completion.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import av
import numpy as np

import seo
import studio
import voice as tts
from build import names, scene_key, stale_lines
from common import FPS, LANGS, ROOT, ffmpeg_exe, read_json, write_json

REVIEW_KEYS = ["facts", "originality", "hook_and_story", "hindi_language", "english_language", "translation", "visual_quality",
               "scene_consistency", "metadata_accuracy"]


def block_mean(y, size=8):
    h, w = (y.shape[0] // size) * size, (y.shape[1] // size) * size
    return y[:h, :w].reshape(h // size, size, w // size, size).mean(axis=(1, 3))


STILL_BELOW = 0.18  # mean change per frame (8x8 blocks) under which a half second reads as a held picture
STILL_LIMIT = 1.0  # seconds


def distinct_sources(sources):
    """Different pages cited; two claims from one page are one source."""
    return len({s["url"].split("#")[0].rstrip("/") for s in sources})


def intelligible(scores):
    """(passed, detail) from each line's speech-to-text similarity: good on average and no line lost."""
    average, weakest = sum(scores) / len(scores), min(range(len(scores)), key=scores.__getitem__)
    ok = average >= 0.75 and scores[weakest] >= 0.6
    return ok, {"similarity": round(average, 3), "weakest_line": weakest, "weakest": round(scores[weakest], 3)}


def held_stretches(changes, fps):
    """changes[i] is how much frame i+1 differs from frame i. Returns (start, end) of every half-second-by-half-second
    run that barely moves for longer than STILL_LIMIT. Catches slow drifts that pass a frozen-frame test."""
    window = max(1, round(fps / 2))
    held = [float(np.mean(changes[i:i + window])) < STILL_BELOW for i in range(0, len(changes), window)]
    runs, start = [], None
    for i, still in enumerate([*held, False]):
        if still and start is None:
            start = i
        elif not still and start is not None:
            begin, end = start * window / fps, min(i * window, len(changes)) / fps
            if end - begin > STILL_LIMIT:
                runs.append((round(begin, 1), round(end, 1)))
            start = None
    return runs


def motion(path, shrink=8, frames_apart=1):
    """Frame-to-frame change of a film. frames_apart is how many real frames lie between two decoded ones."""
    changes, prev = [], None
    with av.open(str(path)) as c:
        for frame in c.decode(c.streams.video[0]):
            small = block_mean(frame.to_ndarray(format="gray")[::shrink, ::shrink].astype(np.int16))
            if prev is not None:
                changes.append(float(np.abs(small - prev).mean()) / frames_apart)
            prev = small
    return changes


def probe_video(path):
    """Decodes every frame, so a truncated or corrupt file fails here."""
    dark, frozen, run, prev, frames = [], 0, 0, None, 0
    with av.open(str(path)) as c:
        v, a = c.streams.video[0], c.streams.audio[0]
        info = {"vcodec": v.codec_context.name, "acodec": a.codec_context.name, "width": v.codec_context.width,
                "height": v.codec_context.height, "fps": float(v.average_rate), "pix_fmt": v.codec_context.pix_fmt}
        for frame in c.decode(v):
            y = frame.to_ndarray(format="gray")[::8, ::8].astype(np.int16)
            if y.max() < 40:  # nothing visible at all
                dark.append(frames)
            small = block_mean(y)  # averaging blocks removes film grain, which otherwise hides a frozen picture
            run = run + 1 if prev is not None and np.abs(small - prev).max() < 3 else 0
            frozen = max(frozen, run)
            prev = small
            frames += 1
    info.update(duration=frames / info["fps"], black_frames=len(dark), longest_still_s=round(frozen / info["fps"], 2))
    return info


def loudness(path):
    log = subprocess.run([ffmpeg_exe(), "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true,silencedetect=n=-38dB:d=1.2",
                          "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    summary = log[log.rindex("Summary:"):]
    return {"lufs": float(re.search(r"I:\s+(-?[\d.]+) LUFS", summary)[1]),
            "true_peak_db": float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", summary)[1]),
            "silences": len(re.findall("silence_start", log))}


def check_srt(path, duration):
    def secs(s):
        h, m, rest = s.split(":")
        return int(h) * 3600 + int(m) * 60 + float(rest.replace(",", "."))
    last, count = 0.0, 0
    for block in path.read_text(encoding="utf-8").strip().split("\n\n"):
        _, times, *rows = block.split("\n")
        a, b = map(secs, times.split(" --> "))
        if not (last <= a + 1e-3 and a < b <= duration + 0.05) or len(rows) > 2 or any(len(r) > 42 for r in rows):
            return False, count
        last, count = b, count + 1
    return count > 0, count


def validate(folder):
    spec = read_json(folder / "video.json")
    timeline = read_json(folder / "assets/timeline.json")
    out = names(folder)
    checks = {}

    def check(name, ok, detail):
        checks[name] = {"pass": bool(ok), "detail": detail}

    missing = [p.name for files in out.values() for p in files.values() if not p.exists() or p.stat().st_size == 0]
    needed = [f"{d}_{lang}.md" for d in ("script/script", "metadata/youtube", "metadata/instagram") for lang in LANGS]
    missing += [r for r in [*needed, "prompts/scene_prompts.md", "research/brief.md", "research/sources.md"]
                if not (folder / r).exists()]
    check("files_present", not missing, missing or "all deliverables present")
    for lang in LANGS:
        video = out[lang]["youtube"]
        if video.exists():
            v = probe_video(video)
            check(f"{lang}_resolution_9x16", (v["width"], v["height"]) == (1080, 1920), f"{v['width']}x{v['height']}")
            check(f"{lang}_codecs", (v["vcodec"], v["acodec"], v["pix_fmt"]) == ("h264", "aac", "yuv420p"),
                  f"{v['vcodec']}/{v['acodec']}/{v['pix_fmt']} {v['fps']:.0f}fps")
            check(f"{lang}_duration", 20 <= v["duration"] <= 90, f"{v['duration']:.1f}s")
            check(f"{lang}_no_black_frames", v["black_frames"] == 0, v["black_frames"])
            check(f"{lang}_no_frozen_video", v["longest_still_s"] <= 1.5, f"longest still {v['longest_still_s']}s")
            a = loudness(video)
            check(f"{lang}_audio_level", -16.5 <= a["lufs"] <= -12 and a["true_peak_db"] <= -0.5 and not a["silences"], a)
            srt = out[lang]["srt"]
            ok, n = check_srt(srt, v["duration"]) if srt.exists() else (False, 0)
            check(f"{lang}_subtitles", ok, f"{n} cues")
            # speech-to-text round trip: a proxy for pronunciation, not a substitute for listening
            # the final mix, so effects that bury speech are caught; line by line, because the recogniser
            # skips passages of a long file and an average would hide a buried line
            # (0.15 s of run-up: cut exactly on the line, the recogniser drops the first words)
            heard = [tts.transcribe(video, lang, max(0.0, l["start"] - 0.15), l["dur"] + 0.15) for l in timeline["lines"]]
            ok, detail = intelligible([tts.similarity(l[lang], h) for l, h in zip(spec["lines"], heard)])
            check(f"{lang}_narration_intelligible", ok, {**detail, "heard": " ".join(heard)})
        y, ig = spec["youtube"][lang], spec["instagram"][lang]
        check(f"{lang}_metadata_limits", len(y["title"]) <= 100 and len(y["hashtags"]) <= 5 and len(ig["hashtags"]) <= 10
              and len(ig["caption"]) <= 2200 and y["description"] != ig["caption"], "title/hashtag limits, distinct per platform")
        bad = seo.problems(spec, lang)
        check(f"{lang}_seo", not bad, "; ".join(bad) or "title shape, search phrase up front, hashtags, language signal")
    # the finals on disk must be of the script and scene as they are now
    # (a later library edit does not disown a finished film, so only this video's scene and beats count)
    silent = next(iter(sorted((folder / "assets").glob(f"silent_{scene_key(folder)}-*.mp4"))), None)
    current = silent is not None and not stale_lines(spec, timeline)
    check("render_is_current", current, "rendered from this video.json, scene and code" if current
          else "video.json or scene.py changed since the render: run `build.py voice` and `render`")
    if current:  # judged on the caption-free film, so that changing words cannot hide a picture that stands still
        held = held_stretches(motion(silent), FPS)
        check("picture_keeps_moving", not held, f"held stretches (s): {held}")
    pages = distinct_sources(spec["sources"])
    check("sources", pages >= 2, f"{pages} different pages for {len(spec['sources'])} claims")

    review = read_json(folder / "review.json") if (folder / "review.json").exists() else {}
    manual = {k: review.get(k, {"pass": False, "note": "not reviewed"}) for k in REVIEW_KEYS}
    passed = all(c["pass"] for c in checks.values()) and all(m["pass"] is True for m in manual.values())
    report = {"slug": spec["slug"], "status": "completed" if passed else "in_progress", "automatic": checks,
              "review": manual, "not_verified": review.get("not_verified", []),
              "files": {lang: {k: str(p.relative_to(ROOT)) for k, p in files.items()} for lang, files in out.items()}}
    write_json(folder / "production_report.json", report)
    db = studio.connect()
    blobs = {"quality_json": report, "metadata_json": {"youtube": spec["youtube"], "instagram": spec["instagram"]}, "sources_json": spec["sources"]}
    meta = {k: spec["meta"][k] for k in studio.META_FIELDS}  # the history must match what was actually made
    script = "\n".join(" ".join(l[lang] for l in spec["lines"]) for lang in LANGS)
    studio.set_status(db, spec["slug"], report["status"], script=script, **meta,
                      **{k: json.dumps(v, ensure_ascii=False) for k, v in blobs.items()})
    studio.export(db)
    for k, c in {**checks, **manual}.items():
        print(("PASS " if c["pass"] else "FAIL ") + k, "" if c["pass"] else c.get("detail", c.get("note")))
    print(report["status"])
    return passed


if __name__ == "__main__":
    sys.exit(0 if validate(Path(sys.argv[1]).resolve()) else 1)
