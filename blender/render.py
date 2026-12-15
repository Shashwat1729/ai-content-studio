"""Run a video's scene inside Blender.

    Blender -b --python blender/render.py -- ASSETS_DIR frames OUT_DIR
    Blender -b --python blender/render.py -- ASSETS_DIR stills OUT_DIR 0.5,3.2,...

ASSETS_DIR holds timeline.json and scene.py. scene.py defines `build(timeline) -> update(t)`.
Existing frames are kept, so an interrupted render resumes where it stopped.
"""
import importlib.util
import json
import sys
import time
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import studio  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
assets, mode, out = Path(args[0]), args[1], Path(args[2])
timeline = json.loads((assets / "timeline.json").read_text(encoding="utf-8"))
spec = importlib.util.spec_from_file_location("scene", assets / "scene.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

scene = studio.reset()
update = module.build(timeline)
scene.render.use_persistent_data = True
out.mkdir(parents=True, exist_ok=True)

if mode == "preview":  # half size, every third frame: enough to judge motion before the full render
    scene.render.resolution_percentage = 50
if mode in ("frames", "preview"):
    step = 3 if mode == "preview" else 1
    jobs = [(i / studio.FPS, out / f"{i // step:05d}.png") for i in range(0, round(timeline["duration"] * studio.FPS), step)]
    jobs = [(t, p) for t, p in jobs if not p.exists()]
else:
    jobs = [(float(t), out / f"t_{float(t):06.2f}.png") for t in args[3].split(",")]

start = time.time()
for n, (t, path) in enumerate(jobs, 1):
    update(t)
    part = path.with_name("part_" + path.name)  # an interrupted write must not look like a finished frame
    scene.render.filepath = str(part)
    bpy.ops.render.render(write_still=True)
    part.replace(path)
    if n % 24 == 0 or n == len(jobs):
        print(f"PROGRESS {n}/{len(jobs)} {(time.time() - start) / n:.2f}s/frame", flush=True)
