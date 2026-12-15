"""Shared paths and helpers."""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "models"
BLENDER_DIR = ROOT / "blender"
BLENDER = ROOT / "tools" / "Blender.app" / "Contents" / "MacOS" / "Blender"
BLENDER_USER = ROOT / "tools" / "blender_user"  # project-local add-ons; the system Blender profile is untouched
SR = 24000  # Kokoro's sample rate
FPS = 24
LANGS = ("hi", "en")


def ffmpeg_exe():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def normalize(text):
    """Letters, digits and matras only, with nukta/chandrabindu variants folded, for fuzzy comparison."""
    text = unicodedata.normalize("NFD", text.lower()).replace("़", "").replace("ँ", "ं")
    return re.sub(r"[^\wऀ-ॿ]|[।॥_]", "", text)
