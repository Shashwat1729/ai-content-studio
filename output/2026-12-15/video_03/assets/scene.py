"""Why a pressure cooker whistles: one cooker, cut open, from open pot to whistle."""
import math
import random

import bpy
from mathutils import Vector

from lib import materials, props, sets, studio
from lib.studio import add, clamp, drift, mix, ramp

R = 0.105  # inner radius of the pot, metres
FLOOR, RIM, WATER = 0.008, 0.135, 0.066
VENT = 0.182  # top of the vent pipe: where the weight rests
PLUG = Vector((-0.066, 0.0, 0.156))  # safety plug, on the lid
CUT = 150.0  # how wide the cooker opens, degrees


def materials_set():
    return {
        "steel": materials.pbr("steel", (0.72, 0.74, 0.78), 0.22, metal=1.0),
        "edge": materials.pbr("edge", (0.80, 0.10, 0.04), 0.40),  # the cut faces, so the wall reads as a wall
        "black": materials.pbr("black", (0.012, 0.012, 0.014), 0.35),
        "weight": materials.pbr("weight", (0.10, 0.10, 0.12), 0.28, metal=0.9),
        "band": materials.pbr("band", (0.75, 0.05, 0.03), 0.35, coat=0.5),
        "water": materials.pbr("pot_water", (0.10, 0.45, 0.95), 0.05, alpha=0.14, emission=(0.1, 0.4, 0.9), strength=0.05),
        "bubble": materials.pbr("bubble", (0.85, 0.95, 1.0), 0.05, alpha=0.55, emission=(0.7, 0.85, 1.0), strength=0.5),
        "steam": props.puff("steam", density=0.34, strength=0.95),
        "cap_cut": materials.pbr("cap_cut", (0.30, 0.31, 0.34), 0.35, metal=0.8),
        "dal": materials.pbr("dal", (0.72, 0.22, 0.0), 0.6),
        "flame": materials.pbr("flame", (0.05, 0.20, 1.0), 0.3, emission=(0.05, 0.25, 1.0), strength=0.9),
        "plug": materials.pbr("plug", (0.95, 0.70, 0.10), 0.3, metal=1.0),
        "text": props.glow("readout", (1.0, 0.95, 0.85), 2.2),
        "fill": props.glow("pressure", (1.0, 0.45, 0.05), 3.0),
    }


def readout(mat, pos, size):
    """A floating number."""
    curve = bpy.data.curves.new("readout", "FONT")
    curve.align_x = curve.align_y = "CENTER"
    curve.size, curve.extrude, curve.offset = size, size * 0.06, size * 0.018  # offset fattens the strokes
    curve.materials.append(mat)
    obj = add(bpy.data.objects.new("readout", curve))
    obj.location, obj.rotation_euler = pos, (math.radians(90), 0, 0)
    return obj


def swarm(name, count, radius, mat, seed):
    """Balls with their own random numbers, so each moves differently but the same way every run."""
    chance = random.Random(seed)
    return [(props.ball(f"{name}{i}", radius, mat, detail=2), [chance.random() for _ in range(4)]) for i in range(count)]


def disc(u, v, radius):
    """Spread two 0..1 numbers evenly over a disc."""
    r, a = math.sqrt(u) * radius, v * math.tau
    return r * math.cos(a), r * math.sin(a)


def build(timeline):
    lines = timeline["lines"]
    start = [line["start"] for line in lines] + [timeline["duration"]]
    part = lambda t, i: clamp((t - start[i]) / (start[i + 1] - start[i]))  # how far through line i
    at = lambda i, k: start[i] + (start[i + 1] - start[i]) * k  # the moment a fraction k into line i
    m = materials_set()

    sets.kitchen(top=-0.040)  # a place to be: counter, tiled wall, shelf, hanging tools

    # ---- the cooker ----
    pot = props.Section("pot", [(R, 0), (R + 0.010, 0.012), (R + 0.015, 0.045), (R + 0.012, 0.095),
                                (R + 0.006, RIM - 0.010), (R + 0.014, RIM), (R, RIM), (R, FLOOR)],
                        m["steel"], m["edge"])
    props.Section("floor", [(0, 0), (R, 0), (R, FLOOR), (0, FLOOR)], m["steel"], m["steel"])
    lid = add(bpy.data.objects.new("lid", None))
    dome = props.Section("dome", [(0.006, 0.150), (0.070, 0.147), (R, RIM), (R + 0.015, RIM), (R + 0.015, 0.143),
                                  (0.070, 0.157), (0.006, 0.161)], m["steel"], m["edge"], parent=lid)
    gasket = props.Section("gasket", [(R - 0.002, 0.130), (R + 0.006, 0.130), (R + 0.006, RIM),
                                      (R - 0.002, RIM)], m["black"], m["black"], parent=lid)
    pipe = props.Section("vent", [(0.0045, 0.156), (0.0095, 0.156), (0.0095, VENT), (0.0045, VENT)],
                         m["steel"], m["edge"], parent=lid, segments=32)
    for side, obj_name in ((1, "handle"), (-1, "helper")):
        length = 0.11 if side > 0 else 0.035
        props.tube(obj_name, [(side * (R + 0.012), 0, 0.138), (side * (R + 0.03), 0, 0.142),
                              (side * (R + 0.03 + length), 0, 0.142)], 0.010, m["black"]).parent = lid

    weight = add(bpy.data.objects.new("weight", None))
    body = props.Section("cap", [(0.0100, 0.174), (0.022, 0.174), (0.026, 0.181), (0.026, 0.198), (0.017, 0.209),
                                 (0.0, 0.212), (0.0, VENT), (0.0100, VENT)], m["weight"], m["cap_cut"], parent=weight,
                         segments=48)
    band = props.Section("band", [(0.0262, 0.184), (0.0272, 0.184), (0.0272, 0.193), (0.0262, 0.193)],
                         m["band"], parent=weight, segments=48)

    plug = props.ball("plug", 0.011, m["plug"], PLUG)
    plug.scale = (1, 1, 0.55)
    plug.parent = lid

    # ---- stove ----
    props.Section("burner", [(0.03, -0.040), (0.095, -0.040), (0.095, -0.028), (0.03, -0.028)], m["black"])
    flames = []
    for i in range(20):
        a = i / 20 * math.tau
        flame = props.Section(f"flame{i}", [(0, 0), (0.0065, 0.002), (0.0055, 0.010), (0.0030, 0.020), (0, 0.032)],
                              m["flame"], m["flame"], segments=12).obj
        flame.location = (0.075 * math.cos(a), 0.075 * math.sin(a), -0.028)
        flames.append((flame, i))

    # ---- contents ----
    water = props.Section("water", [(0, FLOOR), (R - 0.001, FLOOR), (R - 0.001, WATER), (0, WATER)], m["water"])
    grains = swarm("dal", 420, 0.0042, m["dal"], 1)
    bubbles = swarm("bubble", 70, 0.0034, m["bubble"], 2)
    steam = swarm("steam", 90, 0.0080, m["steam"], 3)
    jet = swarm("jet", 110, 0.0085, m["steam"], 4)
    side_jet = swarm("leak", 90, 0.0085, m["steam"], 5)
    clog = props.ball("clog", 0.0085, m["dal"])
    clog.scale = (1, 1, 0.5)
    # readout and pressure bar ride on the camera, close in front of it, so nothing in the scene can cover them
    # They sit on a `hud` that is moved each frame to just inside the focal plane, so depth of field cannot blur them.
    DEPTH, BAR, BAR_H, BAR_Y = 0.12, 0.016, 0.0012, 0.0190
    hud = add(bpy.data.objects.new("hud", None))
    hud.parent = bpy.context.scene.camera
    number = readout(m["text"], (0, 0.0225, -DEPTH), 0.0058)
    number.parent, number.rotation_euler = hud, (0, 0, 0)
    bar_frame, bar_fill = (props.box(name, (0, BAR_Y, -DEPTH), (BAR + 0.0012, BAR_H + 0.0012, 0.0002) if name == "bar_frame"
                                     else (0.0001, BAR_H * 0.7, 0.0002), mat, hud)
                           for name, mat in (("bar_frame", m["black"]), ("bar_fill", m["fill"])))
    for x, power in ((-0.55, 5.0), (0.42, 2.5)):  # tall strip lights: what makes steel look like steel
        strip = studio.area(f"strip{power}", (x, -0.45, 0.16), power, 0.05, (1.0, 0.97, 0.92), (0, 0, 0.08))
        strip.data.shape, strip.data.size_y = "RECTANGLE", 0.6

    # ---- time ----
    def lid_height(t):
        """0 = locked on. Lifts off for the open-pot line, drops back for the next."""
        if t < start[1] or t >= at(2, 0.18):
            return 0.0
        fall = ramp(t, start[2] - 0.05, at(2, 0.18))  # "lock the lid": it drops as the words start
        return 0.42 * (1 - fall * fall)  # out of frame, then it drops in and speeds up as it falls

    def lift(t):
        """How high the weight is off its seat (metres). A real one hops only a few millimetres."""
        hop = lambda a, b, h: h * math.sin(math.pi * clamp((t - a) / (b - a))) if a < t < b else 0.0
        high = hop(0.05, 1.0, 0.007) + hop(1.5, 2.2, 0.005) + hop(2.6, 3.4, 0.006)
        high += hop(at(5, 0.30), at(5, 0.55), 0.008) + hop(at(5, 0.58), at(5, 0.80), 0.007) + hop(at(5, 0.83), at(5, 1.0), 0.006)
        high += hop(at(7, 0.62), at(7, 0.86), 0.007) + hop(at(7, 0.88), at(7, 1.0), 0.005)
        return high + (0.0015 * abs(math.sin(t * 37)) if high > 0 else 0.0)  # it rattles while it is off its seat

    def pressure(t):
        """0 open air .. 1 full pressure."""
        if t < start[1]:
            return 0.9
        if t < start[2]:
            return 0.0
        if t < start[3]:
            return 0.6 * ramp(t, at(2, 0.3), start[3])
        if t < start[5]:
            return 0.6 + 0.4 * ramp(t, start[3], at(3, 0.5))
        if t < start[6]:
            return 1.0 - 0.3 * ramp(t, at(5, 0.3), at(5, 0.55)) * (1 - ramp(t, at(5, 0.58), at(5, 0.7)))
        return mix(1.0, 0.55, ramp(t, at(6, 0.45), at(6, 0.75)))

    def camera(t):
        keys = [  # (time, target, distance, height above target, angle round the pot in degrees)
            (0.0, (0.0, 0, 0.192), 0.36, 0.07, -14),
            (start[1] - 0.01, (0.0, 0, 0.190), 0.30, 0.06, 4),
            (start[1], (0.0, 0, 0.150), 1.05, 0.36, -4),
            (at(1, 0.45), (0.0, 0, 0.085), 0.55, 0.13, 16),
            (at(1, 1.0), (0.0, 0, 0.130), 0.84, 0.30, 8),
            (at(2, 0.55), (0.0, 0, 0.105), 0.90, 0.22, -6),
            (at(2, 1.0), (0.0, 0, 0.100), 0.80, 0.18, 4),
            (at(3, 0.45), (0.0, 0, 0.150), 0.72, 0.15, 6),
            (at(3, 1.0), (0.0, 0, 0.110), 0.52, 0.12, -8),
            (at(4, 0.22), (0.0, 0, 0.176), 0.36, 0.05, -6),
            (at(4, 1.0), (0.0, 0, 0.185), 0.31, 0.04, 6),
            (at(5, 0.5), (0.0, 0, 0.190), 0.34, 0.04, -8),
            (at(5, 1.0), (0.0, 0, 0.200), 0.44, 0.07, 10),
            (at(6, 0.30), (0.0, 0, 0.170), 0.46, 0.09, 4),
            (at(6, 0.70), (-0.045, 0, 0.190), 0.55, 0.13, -12),
            (at(6, 0.97), (0.0, 0, 0.120), 0.95, 0.30, 6),
            (at(7, 0.08), (0.0, 0, 0.120), 0.95, 0.30, 8),
            (at(7, 0.09), (0.0, 0, 0.130), 1.02, 0.32, 8),
            (at(7, 0.45), (0.0, 0, 0.190), 0.50, 0.12, 0),
            (timeline["duration"], (0.0, 0, 0.192), 0.36, 0.07, -14),
        ]
        i = max(0, next((n for n, key in enumerate(keys) if key[0] > t), len(keys)) - 1)
        a, b = keys[i], keys[min(i + 1, len(keys) - 1)]
        k = ramp(t, a[0], b[0]) * 0.7 + clamp((t - a[0]) / max(b[0] - a[0], 1e-6)) * 0.3  # eased, never parked
        target = Vector(a[1]).lerp(Vector(b[1]), k)
        dist, high, angle = (mix(a[j], b[j], k) for j in (2, 3, 4))
        angle = math.radians(angle - 90)
        pos = target + Vector((math.cos(angle) * dist, math.sin(angle) * dist, high))
        studio.look(pos + drift(t, dist * 0.004), target, lens=70, fstop=6.0)  # shallow enough that the kitchen softens, the cooker stays sharp
        return (pos - target).length

    def update(t):
        inside = 1.0 if start[1] <= t < at(7, 0.09) else 0.0  # cut open on a cut of the camera, never animated
        for piece in (pot, dome, gasket, pipe):
            piece.cut(CUT * inside)
        high = lid_height(t)
        lid.location.z = high
        up = lift(t)
        weight.location.z = high + up
        rattle = clamp(up / 0.004)
        weight.rotation_euler = (0.07 * rattle * math.sin(t * 43), 0.07 * rattle * math.cos(t * 29), t * rattle * 1.5)
        for piece in (body, band):  # the weight stays whole until we travel up the vent
            piece.cut(CUT if at(4, 0.2) <= t < at(7, 0.09) else 0.0)
        p = pressure(t)
        heat = 1 - ramp(t, at(6, 0.66), at(6, 0.72)) * (1 - ramp(t, at(7, 0.12), at(7, 0.28)))  # stove off, then on
        for flame, i in flames:
            flame.scale = (heat * (0.9 + 0.15 * math.sin(t * 23 + i)), heat * (0.9 + 0.15 * math.cos(t * 19 + i)),
                           heat * (1.0 + 0.35 * math.sin(t * 17 + i * 2.3) + 0.2 * math.sin(t * 31 + i)))

        inner = inside > 0.02
        boil = 0.35 + 0.65 * (ramp(t, start[1], at(1, 0.5)))
        soft = ramp(t, at(3, 0.5), at(3, 0.98)) * (1 - ramp(t, start[7], at(7, 0.08)))
        water.obj.hide_render = not inner
        for ball, (u, v, w, s) in grains:
            ball.hide_render = not inner
            x, y = disc(u, v, R - 0.008)
            z = FLOOR + 0.004 + w * w * 0.030
            stir = 0.004 * boil * (1 + p)
            ball.location = (x + stir * math.sin(t * 5 + s * 20), y + stir * math.cos(t * 4 + u * 20),
                             z + stir * abs(math.sin(t * 6 + v * 20)))
            swell = 1 + soft * 0.55
            ball.scale = (swell * (0.75 + 0.5 * s), swell * (0.75 + 0.5 * w), swell * mix(0.5, 0.7, soft) * (0.8 + 0.4 * u))
        for ball, (u, v, w, s) in bubbles:
            ball.hide_render = not inner or s > heat  # they die away with the flame
            x, y = disc(u, v, R - 0.01)
            k = (t * (0.55 + 0.6 * s) * boil + w) % 1.0
            ball.location = (x + 0.003 * math.sin(t * 9 + s * 30), y, mix(FLOOR + 0.004, WATER - 0.003, k))
            ball.scale = [0.4 + 0.9 * k] * 3

        crowd = int(len(steam) * clamp(0.25 + 0.75 * p))
        for n, (ball, (u, v, w, s)) in enumerate(steam):
            ball.hide_render = not inner or n >= crowd
            x, y = disc(u, v, R - 0.008)
            speed = 1.5 + 7 * p
            wob = 0.006 + 0.007 * p
            if high > 0.02:  # open pot: it rises out and is gone
                k = (t * (0.5 + 0.4 * s) + w) % 1.0
                ball.location = (x * (1 + 0.5 * k), y * (1 + 0.5 * k), WATER + 0.34 * k)
                ball.scale = [(0.8 + 1.8 * k) * (1 - k * k)] * 3
            else:
                ball.location = (x + wob * math.sin(t * speed * 2 + s * 40), y + wob * math.cos(t * speed * 1.7 + u * 40),
                                 mix(WATER + 0.006, RIM - 0.002, w) + wob * math.sin(t * speed * 2.6 + v * 40))
                ball.scale = [0.45 + 0.9 * s * s] * 3

        for ball, (u, v, w, s) in jet:  # out from under the weight, spreading as it climbs
            k = (t * (1.7 + s) + w) % 1.0
            strength = clamp(up / 0.004) if high < 0.001 else 0.0
            ball.hide_render = strength <= 0.05
            a = u * math.tau
            out = 0.012 + k * (0.05 + 0.08 * v)
            ball.location = (math.cos(a) * (out + 0.014), math.sin(a) * (out + 0.014) * 0.6, 0.174 + k * (0.015 + 0.085 * s))
            ball.scale = [strength * (0.35 + 1.5 * k) * (1 - k ** 3)] * 3

        clogged = ramp(t, at(6, 0.05), at(6, 0.3)) * (1 - ramp(t, at(6, 0.74), at(6, 0.8)))
        clog.hide_render = clogged <= 0.01
        clog.location = (0, 0, mix(0.11, 0.157, clogged))
        blown = ramp(t, at(6, 0.45), at(6, 0.53))
        fitted = ramp(t, at(6, 0.80), at(6, 0.95))  # the replacement
        if t < at(6, 0.78):
            plug.location = PLUG + Vector((-0.02, 0, 0.075)) * blown
            plug.rotation_euler = (0, blown * 4, 0)
        else:
            plug.location = PLUG + Vector((0, 0, 0.09)) * (1 - fitted)
            plug.rotation_euler = (0, 0, 0)
        blown *= 1 - ramp(t, at(6, 0.68), at(6, 0.76))  # the leak stops with the heat off
        for ball, (u, v, w, s) in side_jet:
            k = (t * (1.9 + s) + w) % 1.0
            ball.hide_render = blown <= 0.05
            a = u * math.tau
            spread = k * (0.015 + 0.03 * v)
            ball.location = PLUG + Vector((math.cos(a) * spread - 0.02 * k, math.sin(a) * spread, k * 0.12))
            ball.scale = [blown * (0.3 + 1.6 * k) * (1 - k ** 3)] * 3

        shown = ramp(t, start[1], start[1] + 0.3) * (1 - ramp(t, at(3, 0.8), at(3, 0.9)))
        number.hide_render = shown < 0.02
        pop = 1 + 0.3 * math.sin(math.pi * clamp((t - at(3, 0.45)) / 0.3))  # a pop when it reaches 120
        number.scale = [max(shown, 0.001) * pop] * 3
        if shown >= 0.02:
            degrees = round(mix(100, 120, ramp(t, at(3, 0.0), at(3, 0.45))))
            number.data.body = f"{degrees}°C"
        gauge = ramp(t, at(2, 0.2), at(2, 0.3)) * (1 - ramp(t, at(6, 0.0), at(6, 0.1)))
        for part_ in (bar_frame, bar_fill):
            part_.hide_render = gauge < 0.02
        bar_fill.scale = (max(p * BAR, 0.0001), BAR_H * 0.7, 0.0002)
        bar_fill.location = (-BAR / 2 + p * BAR / 2, BAR_Y, -DEPTH + 0.0005)  # in front of the frame, no z-fighting
        k = 0.93 * camera(t) / DEPTH
        hud.scale = (k, k, k)

    return update
