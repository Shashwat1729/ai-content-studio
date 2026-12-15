"""Hindi and English narration, and the speech-to-text check used by validation.

Three free engines, chosen by the voice name in video.json:
    "hf_alpha"                       Kokoro, local (default)
    "piper:hi_IN-priyamvada-medium"  Piper, local, voice file in models/piper
    "hi-IN-SwaraNeural"              Microsoft neural voices through edge-tts, needs internet
None is a language model; they only turn text into speech."""
import difflib
import os
import shutil
import subprocess
import tempfile

import numpy as np

from common import MODELS, SR, ffmpeg_exe, normalize

DEFAULTS = {"hi": {"name": "hm_omega", "speed": 1.2}, "en": {"name": "am_michael", "speed": 1.1}}
ESPEAK_LANG = {"hi": "hi", "en": "en-us"}
_kokoro = None
_whisper = None
_piper = {}  # loaded Piper voices, so a model is read once per run, not once per line


def _model():
    global _kokoro
    if _kokoro is None:
        import espeakng_loader
        from kokoro_onnx import EspeakConfig, Kokoro
        data = espeakng_loader.get_data_path()
        if len(data) > 100:  # espeak-ng fails on long data paths (upstream skill's workaround)
            short = os.path.join(tempfile.gettempdir(), "kokoro-espeak-ng-data")
            if not os.path.exists(os.path.join(short, "phontab")):
                shutil.copytree(data, short, dirs_exist_ok=True)
            data = short
        _kokoro = Kokoro(str(MODELS / "kokoro-v1.0.onnx"), str(MODELS / "voices-v1.0.bin"),
                         espeak_config=EspeakConfig(lib_path=espeakng_loader.get_library_path(), data_path=data))
    return _kokoro


def engine_of(voice):
    return "piper" if voice.startswith("piper:") else "edge" if voice.endswith("Neural") else "kokoro"


def edge_rate(speed):
    return f"{round((speed - 1) * 100):+d}%"


def _decode(data, suffix):
    """Whatever an engine produced -> mono float32 at SR."""
    with tempfile.NamedTemporaryFile(suffix=suffix) as f:
        f.write(data)
        f.flush()
        raw = subprocess.run([ffmpeg_exe(), "-v", "error", "-i", f.name, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                             check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32)


def _synthesise(text, lang, voice, speed):
    engine = engine_of(voice)
    if engine == "edge":
        import asyncio
        import edge_tts

        async def fetch():
            return b"".join([c["data"] async for c in edge_tts.Communicate(text, voice, rate=edge_rate(speed)).stream()
                             if c["type"] == "audio"])
        return _decode(asyncio.run(fetch()), ".mp3")
    if engine == "piper":
        import io
        import wave
        from piper import PiperVoice, SynthesisConfig
        name = voice.split(":", 1)[1]
        if name not in _piper:
            _piper[name] = PiperVoice.load(str(MODELS / "piper" / f"{name}.onnx"))
        model = _piper[name]
        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as wav:
            model.synthesize_wav(text, wav, syn_config=SynthesisConfig(length_scale=1 / speed))
        return _decode(buffer.getvalue(), ".wav")
    samples, sr = _model().create(text, voice=voice, speed=speed, lang=ESPEAK_LANG[lang])
    assert sr == SR, sr
    return samples


def speak(text, lang, voice, speed):
    """Mono float32 at SR, silence trimmed."""
    samples = _synthesise(text, lang, voice, speed)
    loud = np.where(np.abs(samples) > 0.01)[0]
    if not len(loud):
        raise ValueError(f"{voice} produced silence for: {text[:40]!r}")
    return samples[max(0, loud[0] - int(0.02 * SR)): loud[-1] + int(0.08 * SR)].astype(np.float32)


def transcribe(path, lang, start=0.0, dur=None):
    global _whisper
    if _whisper is None:
        from faster_whisper import WhisperModel
        _whisper = WhisperModel("small", device="cpu", compute_type="int8", download_root=str(MODELS / "whisper"))
    # decode with ffmpeg: faster-whisper's own PyAV decoder breaks on current PyAV releases
    span = ["-ss", str(start), *(["-t", str(dur)] if dur else [])]
    raw = subprocess.run([ffmpeg_exe(), "-v", "error", *span, "-i", str(path), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    segments, _ = _whisper.transcribe(np.frombuffer(raw, np.float32), language=lang, beam_size=5,
                                      condition_on_previous_text=False)
    return " ".join(s.text.strip() for s in segments)


def similarity(script, heard):
    return difflib.SequenceMatcher(None, normalize(script), normalize(heard), autojunk=False).ratio()
