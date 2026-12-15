"""Why fingers wrinkle: one hand, one continuous process."""
import math
import random

import bpy
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

from lib import materials, props, studio
from lib.hand import Hand
from lib.person import Person
from lib.studio import drift, mix, ramp

UP = Vector((0, 0, 1))
SHARP = 128  # see-through surfaces write no depth, so any depth of field would smear them


def build(timeline):
    lines = timeline["lines"]
    start = [line["start"] for line in lines] + [timeline["duration"]]
    part = lambda t, i: studio.clamp((t - start[i]) / (start[i + 1] - start[i]))  # how far through line i
    man = Person()
    hand = Hand(man)
    tip = hand.tips[2]
    wrist, elbow = man.bone("wrist.R"), man.bone("lowerarm01.R")
    chains = [[man.bone(f"finger{f}-{j}.R") for j in (1, 2, 3)] + [man.bone(f"finger{f}-3.R", tail=True)]
              for f in (1, 2, 3)]  # thumb, index, middle: the fingers the median nerve serves
    view = (hand.pad + Vector((0, 0, -0.25))).normalized()  # looking at the finger pads
    water = props.water()

    # drops that land on the pads and soak in (they stop at the surface, never inside it)
    spots = [(p, n) for p, n in props.scatter(hand.co, hand.normals, view, 60, spacing=0.008)
             if (p - tip).length < 0.06][:18]
    soak = [props.ball(f"soak{i}", 0.0024, water) for i in range(len(spots))]
    beads = props.droplets("bead", spots[::3], water, [0.0017] * len(spots[::3]))

    # water running along the grooves and off the fingertips
    skin = KDTree(len(hand.co))
    for i, point in enumerate(hand.co):
        skin.insert(point, i)
    skin.balance()
    chance = random.Random(3)
    runs = []  # (drop, path along the skin, when it sets off)
    for f in (1, 2, 3):
        head, end = man.bone(f"finger{f + 1}-2.R"), man.bone(f"finger{f + 1}-3.R", tail=True)
        along = (end - head).normalized()
        side = along.cross(view).normalized()
        for k in range(5):
            here = head + side * chance.uniform(-0.004, 0.004) + view * 0.012
            steps = []
            for s in range(14):
                _, index, _ = skin.find(here + along * s * (end - head).length / 13)
                steps.append(Vector(hand.co[index]) + Vector(hand.normals[index]) * 0.0011)
            runs.append((props.ball(f"run{f}_{k}", 0.0015, water), steps, chance.uniform(0, 1)))
    run_drops = [drop for drop, _, _ in runs]

    # the inside of the hand, seen through a glassy copy of it
    ghost = bpy.data.objects.new("ghost", hand.obj.data.copy())
    bpy.context.scene.collection.objects.link(ghost)
    ghost.shape_key_clear()
    ghost.data.materials.clear()
    ghost.data.materials.append(props.xray(color=(0.05, 0.22, 0.70), strength=1.0, fill=0.28))
    ghost.data.polygons.foreach_set("material_index", [0] * len(ghost.data.polygons))
    outline = ghost.copy()  # the fingertip's size before it shrank
    outline.data = ghost.data.copy()
    outline.data.materials[0] = props.xray("outline", color=(0.9, 0.97, 1.0), strength=0.9)
    bpy.context.scene.collection.objects.link(outline)

    live, dead = props.glow("live", (1.0, 0.70, 0.03), 2.2), materials.pbr("dead", (0.42, 0.42, 0.44), 0.7)
    blood = materials.pbr("blood", (0.55, 0.01, 0.015), 0.3, emission=(0.9, 0.03, 0.03), strength=0.5)
    cut = mix(wrist, tip, 0.06)  # where the nerve breaks
    stump = mix(wrist, tip, 0.13)  # where it starts again
    fork = mix(wrist, tip, 0.24)
    trunk = [props.tube("trunk", [elbow, mix(elbow, wrist, 0.6), cut], 0.0042, live),
             props.tube("bridge", [cut, stump], 0.0042, live),
             props.tube("branch", [stump, fork], 0.0042, live)]
    nerves = [props.tube(f"nerve{i}", [fork, *chain], 0.0016, live) for i, chain in enumerate(chains)]
    right = (-view).cross(UP).normalized()
    vessels = [props.tube(f"vessel{i}{s}", [wrist + right * s * 0.009,
                          *[p + right * s * 0.0052 * (1 if k < 3 else 0.35) for k, p in enumerate(chain)]], 0.0012, blood)
               for i, chain in enumerate(chains) for s in (-1, 1)]
    # the second nerve, for the little finger and half the ring finger: it stays alive when the first one breaks
    little_side = (hand.tips[4] - hand.tips[1]).normalized()
    other = [[elbow + little_side * 0.012, wrist + little_side * 0.022,
              *[man.bone(f"finger{f}-{j}.R") + little_side * shift for j in (1, 2, 3)],
              man.bone(f"finger{f}-3.R", tail=True) + little_side * shift]
             for f, shift in ((5, 0.0), (4, 0.004))]
    nerves_other = [props.tube(f"other{i}", route, 0.0018, live) for i, route in enumerate(other)]
    spark = props.glow("pulse", (1.0, 0.92, 0.45), 8.0)
    pulses = [props.ball(f"pulse{i}", 0.0024, spark) for i in range(9)]
    pulses_other = [props.ball(f"other_pulse{i}", 0.0024, spark) for i in range(6)]
    burst = props.glow("cut", (1.0, 0.25, 0.04), 7.0)
    flash = []  # spikes through one centre, lying in the picture plane: a burst, not a ball
    across = view.orthogonal().normalized()
    for i in range(6):
        spike = props.ball(f"flash{i}", 0.001, burst, mix(cut, stump, 0.5))
        spike.rotation_mode = "QUATERNION"
        spike.rotation_quaternion = UP.rotation_difference(Matrix.Rotation(i * math.pi / 6, 3, view) @ across)
        flash.append((spike, 1.0 if i % 2 else 0.6))

    inside = [ghost, *trunk, *nerves, *nerves_other, *vessels, *pulses, *pulses_other]
    sets = {"hand": [hand.obj], "soak": soak, "beads": beads, "runs": run_drops, "inside": inside, "flash": [spike for spike, _ in flash],
            "outline": [outline]}

    def show(*names):
        visible = {o.name for n in names for o in sets[n]}
        for group in sets.values():
            for obj in group:
                obj.hide_render = obj.hide_viewport = obj.name not in visible

    # ---- one camera for the whole film ----
    hand_mid = mix(wrist, tip, 0.63)
    at_wrist = mix(wrist, tip, 0.20)

    def camera(t, target, distance, turn=0.0, fstop=11):
        direction = Matrix.Rotation(turn + 0.16 * math.sin(t * 0.8), 3, "Z") @ view  # a slow arc: never still
        studio.look(target + direction * distance + drift(t, distance * 0.004), target, 85, fstop,
                    focus=target + direction * 0.008, lift=0.10)

    def nerve_signal(t, broken, squeeze):
        trunk[1].hide_render = trunk[1].hide_viewport = broken
        for tube in (trunk[2], *nerves):
            tube.data.materials[0] = dead if broken else live
        for tube in vessels:
            tube.data.bevel_depth = 0.0019 * (1 - 0.75 * squeeze)
        for i, pulse in enumerate(pulses):
            # pulses run from the arm to the fingertips, and pile up at the break once there is one
            route = [elbow, wrist, cut] if broken else [elbow, wrist, fork, *chains[i % 3]]
            pulse.location = props.along(route, (t * 0.55 + i / 9) % 1.0)
        for i, pulse in enumerate(pulses_other):
            pulse.location = props.along(other[i % 2], (t * 0.55 + i / 6) % 1.0)

    def soaking(u):
        for i, (drop, (pos, normal)) in enumerate(zip(soak, spots)):
            k = u * 2.4 - i * 0.07
            fall, gone = ramp(k, 0.0, 0.45), ramp(k, 0.6, 1.0)
            rest = pos + normal * 0.0015
            drop.location = mix(rest + view * 0.035 + UP * 0.03, rest, fall)
            drop.scale = ((1 - gone) * (1 if k > 0 else 0),) * 3

    def forming(t):  # line 0: smooth skin crumples
        show("hand", "beads")
        hand.set(ramp(t, 0.15, 1.3))
        u = part(t, 0)
        camera(t, mix(tip + UP * 0.040, tip + UP * 0.028, u), mix(0.34, 0.22, ramp(u, 0, 1)), turn=mix(-0.2, 0.1, u))

    def soaking_in(t):  # line 1: rewind to smooth, then the water arrives
        show("hand", "soak")
        hand.set(1 - ramp(t, start[1], start[1] + 0.7))
        u = part(t, 1)
        soaking(u)
        camera(t, mix(tip + UP * 0.028, tip + UP * 0.012, u), mix(0.22, 0.30, ramp(u, 0, 0.3)) - 0.09 * u, turn=mix(0.1, -0.25, u))

    def under_the_skin(t):  # line 2
        show("inside")
        u = part(t, 2)
        nerve_signal(t, False, ramp(u, 0.3, 0.85))
        camera(t, mix(hand_mid, mix(wrist, tip, 0.86), ramp(u, 0.25, 1.0)), mix(0.55, 0.30, ramp(u, 0.2, 1.0)), fstop=SHARP)

    def folding(t):  # line 3
        show("hand", "outline")
        u = part(t, 3)
        hand.set(ramp(u, 0.3, 0.9), swell=-0.75 * ramp(u, 0.05, 0.5))
        camera(t, tip + UP * 0.024, mix(0.30, 0.20, ramp(u, 0, 1)), turn=mix(-0.25, 0.25, u), fstop=SHARP)

    def proof(t):  # line 4: the nerve breaks; only the other nerve's fingers wrinkle
        u = part(t, 4)
        bang = max(0.0, 1.0 - abs(u - 0.37) * 8)
        for spike, reach in flash:
            spike.scale = (1.3 * bang, 1.3 * bang, 17 * bang * reach)
        if u < 0.55:
            show("inside", "flash")
            nerve_signal(t, u > 0.34, 0.0)
            shake = Vector((math.sin(t * 60), 0, math.cos(t * 47))) * 0.0025 * max(0.0, 1 - abs(u - 0.38) * 9)
            camera(t, mix(hand_mid, at_wrist, ramp(u, 0.0, 0.22)) + shake, mix(0.50, 0.24, ramp(u, 0.0, 0.25)), fstop=SHARP)
        else:
            show("hand")
            hand.set(0.0, ulnar=ramp(u, 0.6, 0.85))
            # all five fingers stay in frame: the smooth ones are the point of the sentence
            camera(t, mix(wrist, tip, 0.73), mix(0.66, 0.58, ramp(u, 0.55, 1.0)), turn=mix(-0.45, 0.3, ramp(u, 0.55, 1.0)))

    def why(t):  # line 5: water runs down the ridges and drips away
        show("hand", "runs")
        hand.set(1.0)
        u = part(t, 5)
        for drop, steps, offset in runs:
            k = (u * 2.6 + offset) % 1.0
            if k < 0.7:
                drop.location = props.along(steps, k / 0.7)
            else:  # off the end, falling
                drop.location = steps[-1] - UP * ((k - 0.7) / 0.3) ** 2 * 0.05
        camera(t, tip + UP * mix(0.004, 0.018, u), mix(0.21, 0.29, ramp(u, 0, 1)), turn=mix(-0.45, 0.35, u))

    def closing(t):  # line 6: back to the start, ending smooth so the film loops
        show("hand", "beads")
        u = part(t, 6)
        hand.set(1 - ramp(t, start[7] - 0.8, start[7] - 0.05))
        camera(t, mix(tip + UP * 0.020, tip + UP * 0.040, ramp(u, 0.2, 1)), mix(0.20, 0.34, ramp(u, 0, 1)), turn=mix(0.3, -0.2, u))

    shots = [forming, soaking_in, under_the_skin, folding, proof, why, closing]

    def update(t):
        index = max(i for i in range(len(shots)) if t >= start[i])
        return shots[index](t)

    return update
