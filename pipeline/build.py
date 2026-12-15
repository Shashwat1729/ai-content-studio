"""Orchestrates one video. Every step is re-runnable; outputs live in the video's own folder.

    build.py new SPEC.json [DATE]      claim the next slot for that date and create the folder
    build.py voice DIR [--keep]        both narrations -> assets/timeline.json + assets/audio/
                                       --keep: fit new wording into the beats already rendered
    build.py stills DIR 1.0,5.2,...    preview frames into assets/stills/
    build.py sheet DIR                 two stills per narration line, tiled into assets/sheet.jpg (look at it)
    build.py preview DIR               half-size silent film in a few minutes, lists stretches that barely move
    build.py render DIR                picture once, then a captioned and mixed video per language
    then: validate.py DIR
"""
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

import audio
import studio
import subtitles
import voice as tts
from common import BLENDER, BLENDER_DIR, BLENDER_USER, FPS, LANGS, ROOT, SR, ffmpeg_exe, read_json, write_json

SUBDIRS = ["final", "metadata", "script", "subtitles", "research", "assets", "assets/audio", "prompts"]
GAP = 0.14  # seconds between narration lines


def new(spec_path, date=None):
    spec = read_json(spec_path)
    date = date or datetime.date.today().isoformat()
    db = studio.connect()
    hits = studio.similar(db, spec["meta"], exclude=spec["slug"])
    if hits and not spec.get("duplicate_reviewed"):
        raise SystemExit(f"possible repeat of {hits}. Change the topic, or set duplicate_reviewed with the reason.")
    row = db.execute("SELECT output_dir FROM videos WHERE slug=?", (spec["slug"],)).fetchone()
    if row:
        print(row["output_dir"])
        return
    slot = studio.next_slot(db, date)
    folder = ROOT / "output" / date / f"video_{slot:02d}"
    if folder.exists() and any(folder.iterdir()):
        raise SystemExit(f"{folder} already has files but no database entry; not overwriting")
    rel = folder.relative_to(ROOT)
    studio.claim(db, date, spec["slug"], spec["meta"], rel)  # raises before anything is created
    for sub in SUBDIRS:
        (folder / sub).mkdir(parents=True, exist_ok=True)
    shutil.copy(spec_path, folder / "video.json")
    studio.export(db)
    print(rel)


def beats(spec_lines, clips, fixed=None):
    """One shared picture: each line lasts as long as its longer narration.

    clips[lang] is a list of sample arrays. Returns (timeline lines, {lang: track}, duration)."""
    lines, tracks, t = [], {lang: [] for lang in clips}, 0.0
    for i, line in enumerate(spec_lines):
        voiced = {lang: len(clips[lang][i]) / SR for lang in clips}
        gap = GAP + (0.18 if any(line[lang].rstrip().endswith(("?", "!")) for lang in clips) else 0)
        samples = round(fixed[i] * SR) if fixed else int((max(voiced.values()) + gap) * SR)
        if max(voiced.values()) > samples / SR:
            raise ValueError(f"line {i} takes {max(voiced.values()):.2f}s but its beat is {samples / SR:.2f}s")
        for lang in clips:
            tracks[lang] += [clips[lang][i], np.zeros(samples - len(clips[lang][i]), np.float32)]
        lines.append({**line, "start": round(t, 3), "dur": round(samples / SR, 3),
                      "voiced": {lang: round(v, 3) for lang, v in voiced.items()}})
        t += samples / SR
    duration = round((t + 0.25) * FPS) / FPS  # a short tail, on a frame boundary
    return lines, {lang: np.concatenate(track) for lang, track in tracks.items()}, duration


def speak_line(line, lang, cfg, room=None):
    """Narration for one line; if it must fit `room` seconds, read it a little faster (at most 0.25 more)."""
    for step in range(6):
        clip = tts.speak(line.get(f"say_{lang}", line[lang]), lang, cfg["name"], cfg["speed"] + 0.05 * step)
        if room is None or len(clip) / SR <= room - 0.06:
            break
    return clip


def voice_step(folder, keep=False):
    spec = read_json(folder / "video.json")
    fixed = [l["dur"] for l in read_json(folder / "assets/timeline.json")["lines"]] if keep else None
    if fixed and len(fixed) != len(spec["lines"]):
        raise SystemExit("--keep needs the same number of lines as the rendered timeline")
    clips = {}
    for lang in LANGS:
        cfg = {**tts.DEFAULTS[lang], **spec.get("voice", {}).get(lang, {})}
        clips[lang] = [speak_line(line, lang, cfg, fixed and fixed[i]) for i, line in enumerate(spec["lines"])]
    lines, tracks, duration = beats(spec["lines"], clips, fixed)
    if keep:  # the same beats add up to the same film, so the rendered picture stays valid
        duration = read_json(folder / "assets/timeline.json")["duration"]
    for lang, track in tracks.items():
        sf.write(folder / "assets/audio" / f"voice_{lang}.wav", track, SR)
    write_json(folder / "assets/timeline.json", {"duration": duration, "fps": FPS, "lines": lines})
    print(f"duration {duration:.2f}s, {len(lines)} lines")
    for i, l in enumerate(lines):
        uneven = abs(l["voiced"]["hi"] - l["voiced"]["en"]) > 0.9
        print(f"  {i:2d} {l['start']:6.2f} hi {l['voiced']['hi']:.2f}  en {l['voiced']['en']:.2f}" +
              ("   <- uneven: one language will sit silent; rebalance the wording" if uneven else ""))


def blender(folder, mode, out, *args):
    env = {**os.environ, "BLENDER_USER_RESOURCES": str(BLENDER_USER)}
    run = subprocess.Popen([str(BLENDER), "-b", "--python-exit-code", "1", "--python", str(BLENDER_DIR / "render.py"),
                            "--", str(folder / "assets"), mode, str(out), *args],
                           env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    tail = []
    for line in run.stdout:
        tail = (tail + [line])[-30:]
        if line.startswith(("PROGRESS", "HAND")):
            print(line, end="", flush=True)
    if run.wait():
        raise SystemExit("Blender failed:\n" + "".join(tail))


def scene_key(folder):
    """This video's own inputs to the picture: its scene and its beat timing."""
    timeline = read_json(folder / "assets/timeline.json")
    digest = hashlib.sha256((folder / "assets/scene.py").read_bytes())
    digest.update(json.dumps([timeline["duration"], [[l["start"], l["dur"]] for l in timeline["lines"]]]).encode())
    return digest.hexdigest()[:12]


def picture_key(folder):
    """scene_key plus the shared Blender code, so `render` redraws after a library edit."""
    digest = hashlib.sha256()
    for path in sorted(BLENDER_DIR.rglob("*.py")):
        digest.update(path.read_bytes())
    return f"{scene_key(folder)}-{digest.hexdigest()[:12]}"


def stills(folder, times):
    out = folder / "assets/stills"
    shutil.rmtree(out, ignore_errors=True)
    blender(folder, "stills", out, ",".join(f"{t:.2f}" for t in times))
    return sorted(out.glob("t_*.png"))


def sheet(folder):
    from PIL import Image, ImageDraw
    lines = read_json(folder / "assets/timeline.json")["lines"]
    files = stills(folder, [l["start"] + l["dur"] * f for l in lines for f in (0.2, 0.85)])
    w, h, cols = 270, 480, 6
    canvas = Image.new("RGB", (w * cols, h * ((len(files) + cols - 1) // cols)), "white")
    for i, f in enumerate(files):
        im = Image.open(f).convert("RGB").resize((w, h))
        ImageDraw.Draw(im).text((8, 8), f"line {i // 2} t={f.stem[2:]}", fill="yellow")
        canvas.paste(im, ((i % cols) * w, (i // cols) * h))
    canvas.save(folder / "assets/sheet.jpg", quality=88)
    print(folder / "assets/sheet.jpg")


def preview(folder):
    """A quick silent film at half size and 8 fps, with the stretches where the picture barely moves."""
    from validate import held_stretches, motion
    frames = folder / "assets/preview_frames"
    shutil.rmtree(frames, ignore_errors=True)
    blender(folder, "preview", frames)
    out = folder / "assets/preview.mp4"
    ffmpeg("-framerate", FPS / 3, "-i", frames / "%05d.png", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", out)
    shutil.rmtree(frames)
    print(out)
    print("held stretches (s):", held_stretches(motion(out, shrink=4, frames_apart=3), FPS / 3))


def names(folder):
    spec = read_json(folder / "video.json")
    stem = f"{folder.parent.name}_v{folder.name[-2:]}_{spec['slug']}"
    final = folder / "final"
    return {lang: {"youtube": final / f"{stem}_{lang}_youtube.mp4", "instagram": final / f"{stem}_{lang}_instagram.mp4",
                   "thumbnail": final / f"{stem}_{lang}_thumbnail.png", "srt": folder / "subtitles" / f"{stem}.{lang}.srt"}
            for lang in LANGS}


def stale_lines(spec, timeline):
    """True when video.json was edited after `voice`, so audio, timing and words no longer match it."""
    spoken = [{k: v for k, v in line.items() if k not in ("start", "dur", "voiced")} for line in timeline["lines"]]
    return spoken != spec["lines"]


def ffmpeg(*args, cwd=None):
    subprocess.run([ffmpeg_exe(), "-y", "-v", "error", *map(str, args)], check=True, cwd=cwd)


def picture(folder):
    """The silent, caption-free film, shared by every language."""
    key = picture_key(folder)
    silent = folder / "assets" / f"silent_{key}.mp4"
    for stale in (folder / "assets").glob("frames_*"):
        if stale.name != f"frames_{key}":  # half a render of an older cut
            shutil.rmtree(stale)
    if not silent.exists():
        frames = folder / "assets" / f"frames_{key}"
        blender(folder, "frames", frames)
        part = silent.with_suffix(".part.mp4")
        ffmpeg("-framerate", FPS, "-i", frames / "%05d.png", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
               "-pix_fmt", "yuv420p", part)
        part.replace(silent)
        shutil.rmtree(frames)
        for old in (folder / "assets").glob("silent_*.mp4"):
            if old != silent:
                old.unlink()
    return silent


def render(folder):
    spec = read_json(folder / "video.json")
    timeline = read_json(folder / "assets/timeline.json")
    if stale_lines(spec, timeline):
        raise SystemExit("video.json lines changed since the voice step; run `build.py voice` first")
    silent = picture(folder)
    out = names(folder)
    assets = folder / "assets"
    for lang in LANGS:
        # broadcast-style voice polish: clear rumble, add presence, even out the level
        polished = assets / "audio" / f"voice_{lang}_fx.wav"
        ffmpeg("-i", assets / "audio" / f"voice_{lang}.wav", "-af",
               "highpass=f=75,equalizer=f=220:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1:g=3.5,"
               "acompressor=threshold=-18dB:ratio=3:attack=6:release=90:makeup=2", "-ar", SR, polished)
        track, sr = sf.read(polished, dtype="float32")
        mixed = assets / "audio" / f"mix_{lang}.wav"
        sf.write(mixed, audio.mix(track, timeline["lines"], timeline["duration"]), sr)
        cues = subtitles.cues(timeline["lines"], lang)
        out[lang]["srt"].write_text(subtitles.to_srt(cues), encoding="utf-8")
        (assets / f"captions_{lang}.ass").write_text(subtitles.to_ass(cues, lang), encoding="utf-8")
        # cwd=assets keeps the filter's file name free of characters it would need escaped
        ffmpeg("-i", silent, "-i", mixed, "-map", "0:v", "-map", "1:a", "-vf", f"ass=captions_{lang}.ass",
               "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
               "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k",
               "-t", f"{timeline['duration']:.3f}", "-movflags", "+faststart", out[lang]["youtube"], cwd=assets)
        # Same master for both platforms: the caption position already clears both apps' UI.
        shutil.copy(out[lang]["youtube"], out[lang]["instagram"])
        thumbnail(folder, spec, silent, lang, out[lang]["thumbnail"])
        print(out[lang]["youtube"].relative_to(ROOT))
    documents(folder, spec, timeline)


def thumbnail(folder, spec, silent, lang, path):
    cfg = spec["thumbnail"]
    assets = folder / "assets"
    text = [{"start": 0, "end": 9, "text": cfg[lang]}]
    (assets / f"thumb_{lang}.ass").write_text(subtitles.to_ass(text, lang, size=270, y=cfg.get("y", 1330)),
                                              encoding="utf-8")
    frame = assets / "thumb_frame.png"
    ffmpeg("-ss", cfg["t"], "-i", silent, "-frames:v", "1", frame)
    ffmpeg("-i", frame, "-vf", f"ass=thumb_{lang}.ass", "-frames:v", "1", path, cwd=assets)
    frame.unlink()


def documents(folder, spec, timeline):
    def put(rel, text):
        (folder / rel).write_text(text.rstrip() + "\n", encoding="utf-8")

    title = spec["meta"]["topic"]
    for lang, label in (("hi", "Hindi"), ("en", "English")):
        put(f"script/script_{lang}.md", f"# {title}: {label} narration\n\n" + "\n\n".join(l[lang] for l in spec["lines"]))
        y, ig = spec["youtube"][lang], spec["instagram"][lang]
        put(f"metadata/youtube_{lang}.md", f"# YouTube Shorts ({label})\n\n**Title:** {y['title']}\n\n"
            f"**Description:**\n\n{y['description']}\n\n{' '.join(y['hashtags'])}\n\n**Tags:** {', '.join(y['tags'])}\n\n"
            f"**Keywords:** {', '.join(y['keywords'])}\n\n**Pinned comment:** {y['pinned_comment']}\n\n"
            f"**Thumbnail text:** {spec['thumbnail'][lang]}")
        put(f"metadata/instagram_{lang}.md", f"# Instagram Reels ({label})\n\n**Caption:**\n\n{ig['caption']}\n\n"
            f"{ig['cta']}\n\n{' '.join(ig['hashtags'])}\n\n**Keywords:** {', '.join(ig['keywords'])}\n\n"
            f"**Cover text:** {spec['thumbnail'][lang]}")
    put("prompts/scene_prompts.md", f"# {title}: scene plan\n\nImplemented as code in ../assets/scene.py.\n\n" + "\n".join(
        f"## Line {i + 1} ({l['start']:.2f}s, {l['dur']:.2f}s)\n\n- Narration: {l['en']}\n- Visual: {l['visual']}\n"
        f"- Sound: {', '.join(l.get('sfx', [])) or 'music bed only'}\n" for i, l in enumerate(timeline["lines"])))
    put("research/sources.md", "# Sources\n\n" + "\n".join(f"- {s['claim']}\n  {s['url']}" for s in spec["sources"]))


def main(argv):
    if not argv:
        raise SystemExit(__doc__)
    cmd, args = argv[0], argv[1:]
    if cmd == "new":
        return new(Path(args[0]), *args[1:])
    folder = Path(args[0]).resolve()
    if cmd == "voice":
        voice_step(folder, "--keep" in args)
    elif cmd == "stills":
        print(*stills(folder, [float(t) for t in args[1].split(",")]), sep="\n")
    elif cmd == "sheet":
        sheet(folder)
    elif cmd == "preview":
        preview(folder)
    elif cmd == "render":
        render(folder)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
