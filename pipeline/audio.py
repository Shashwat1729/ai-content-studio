"""Original, synthesised sound design (no samples, so nothing to license) and the final mix."""
import numpy as np

from common import SR

rng = np.random.default_rng(7)


def _t(sec):
    return np.arange(int(sec * SR)) / SR


def _lowpass(x, cutoff):
    """One-pole low-pass; cutoff may be a per-sample array."""
    a = 1 - np.exp(-2 * np.pi * np.broadcast_to(cutoff, x.shape) / SR)
    y, acc = np.empty_like(x), 0.0
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc)
        y[i] = acc
    return y


def whoosh(sec=0.45):
    t = _t(sec)
    env = np.sin(np.pi * t / sec) ** 2
    return _lowpass(rng.standard_normal(len(t)), 300 + 3500 * env) * env * 0.5


def boom(sec=1.1):
    t = _t(sec)
    return (np.sin(2 * np.pi * (42 * t + 30 * (1 - np.exp(-t * 9)) / 9)) * np.exp(-t * 3.5) * 0.8
            + _lowpass(rng.standard_normal(len(t)), 500) * np.exp(-t * 9) * 0.8)


def shimmer(sec=1.4):
    t = _t(sec)
    out = sum(np.sin(2 * np.pi * f * t + p) * np.exp(-t * d) for f, p, d in
              [(1568, 0, 3), (2093, 1, 3.6), (2637, 2, 4.2), (3136, 3, 5)])
    return out * np.minimum(1, t / 0.08) * 0.06


def riser(sec=1.3):
    t = _t(sec)
    k = t / sec
    return (np.sin(2 * np.pi * (180 * t + 260 * t ** 2 / sec)) * 0.12
            + _lowpass(rng.standard_normal(len(t)), 200 + 3000 * k) * 0.35) * k ** 2 * np.minimum(1, (sec - t) / 0.05)


def pop(sec=0.12):
    t = _t(sec)
    return np.sin(2 * np.pi * (320 * t + 900 * t ** 2 / sec)) * np.exp(-t * 28) * 0.45


def impact(sec=0.6):
    t = _t(sec)
    return (np.sin(2 * np.pi * 70 * t) * np.exp(-t * 9) + _lowpass(rng.standard_normal(len(t)), 2200) * np.exp(-t * 18)) * 0.7


def clink(sec=0.35):
    t = _t(sec)
    return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in [(3120, 18), (4710, 26), (6230, 34)]) * 0.16


def drip(sec=0.14):
    t = _t(sec)
    return np.sin(2 * np.pi * (700 * t + 2600 * t ** 2 / sec)) * np.exp(-t * 30) * 0.3


def heartbeat(sec=1.4):
    t = _t(sec)
    out = np.zeros(len(t))
    for at, level in ((0.0, 1.0), (0.22, 0.7), (0.8, 0.9), (1.02, 0.6)):
        u = t - at
        m = u >= 0
        out[m] += np.sin(2 * np.pi * 52 * u[m]) * np.exp(-u[m] * 22) * level
    return out * 0.8


def tick(sec=0.07):
    t = _t(sec)
    return np.sin(2 * np.pi * 1250 * t) * np.exp(-t * 70) * 0.35


def sizzle(sec=1.8):
    t = _t(sec)
    noise = rng.standard_normal(len(t))
    hiss = noise - _lowpass(noise, 2500)
    return hiss * (np.sin(np.pi * t / sec)) * (0.7 + 0.3 * np.sin(2 * np.pi * 23 * t)) * 0.12


def whistle(sec=1.3):
    """A cooker weight going off: a narrow hiss around 2.6 kHz that flutters as the weight rattles."""
    t = _t(sec)
    noise = rng.standard_normal(len(t))
    band = _lowpass(noise, 4200) - _lowpass(noise, 1700)
    tone = np.sin(2 * np.pi * np.cumsum(2600 + 90 * np.sin(2 * np.pi * 7 * t)) / SR)
    flutter = 0.72 + 0.28 * np.sin(2 * np.pi * 19 * t)
    env = np.minimum(1, t / 0.05) * np.minimum(1, (sec - t) / 0.35)
    return (band * 0.9 + tone * 0.22) * flutter * env * 0.45


SFX = {"whistle": whistle, "whoosh": whoosh, "boom": boom, "shimmer": shimmer, "riser": riser, "tick": tick, "sizzle": sizzle,
       "pop": pop, "impact": impact, "heartbeat": heartbeat, "clink": clink, "drip": drip}


def events(lines):
    """(seconds, name) for every effect. "name" sits on the cut, "name@0.5" halfway through the line.
    A riser is the exception: it *ends* at its position, so "riser@1" leads into the next cut."""
    out = []
    for i, line in enumerate(lines):
        for spec in line.get("sfx", []):
            name, _, frac = spec.partition("@")
            at = line["start"] + float(frac or 0) * line["dur"]
            if name == "riser":
                at -= len(SFX[name]()) / SR
            elif name == "whoosh" and not frac and i:  # straddles the cut
                at -= 0.22
            out.append((max(0.0, at), name))
    return sorted(out)


def music(sec):
    """Quiet minor-key pad with a soft pulse; original."""
    t = _t(sec)
    out = np.zeros(len(t))
    chords = [(110.0, 130.81, 164.81), (87.31, 130.81, 174.61), (130.81, 164.81, 196.0), (98.0, 146.83, 196.0)]
    bar = 3.2
    for n in range(int(sec / bar) + 1):
        a, b = int(n * bar * SR), min(len(t), int((n + 1) * bar * SR))
        if a >= b:
            break
        u = t[a:b] - n * bar
        env = np.minimum(1, u / 0.5) * np.minimum(1, (bar - u) / 0.5)
        for f in chords[n % 4]:
            out[a:b] += (np.sin(2 * np.pi * f * u) + 0.35 * np.sin(2 * np.pi * f * 2.003 * u)) * env * 0.05
        for beat in np.arange(0, bar, 0.8):
            v = u - beat
            m = (v >= 0) & (v < 0.3)
            out[a:b][m] += np.sin(2 * np.pi * chords[n % 4][0] / 2 * v[m]) * np.exp(-v[m] * 14) * 0.12
    return out * np.minimum(1, t / 0.6) * np.minimum(1, (sec - t) / 0.8)


def mix(voice_track, lines, duration):
    """voice_track: float array; lines: timeline lines with start and sfx."""
    n = int(duration * SR)
    out = np.zeros(n)
    voice = np.zeros(n)
    voice[:min(n, len(voice_track))] = voice_track[:n]
    voice *= 0.89 / max(1e-6, np.abs(voice).max())
    fx = np.zeros(n)
    for seconds, name in events(lines):
        clip, at = SFX[name](), int(seconds * SR)
        if at < n:
            fx[at:at + len(clip)] += clip[:n - at]
    # duck the bed under speech (50 ms window envelope)
    k = int(0.05 * SR)
    speaking = np.convolve(np.abs(voice), np.ones(k) / k, mode="same")
    duck = 1 - 0.55 * np.clip(speaking / 0.05, 0, 1)
    bed = music(duration)[:n] * duck * 0.8
    for line in lines:  # silence the bed just before a twist so the hit lands
        if line.get("twist"):
            a, b = max(0, int((line["start"] - 0.55) * SR)), min(n, int((line["start"] + 0.1) * SR))
            bed[a:b] *= np.linspace(1, 0, b - a) ** 0.3 * 0.1
    out = voice + fx * 0.5 + bed
    return np.tanh(out * 0.95).astype(np.float32)
