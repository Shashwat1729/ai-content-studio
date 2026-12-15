"""The house look: saturated blue backdrop, soft three-point light, filmic colour, one camera."""
import math

import bpy
from mathutils import Vector

FPS = 24
# name: (right, up, towards camera, watts) measured from the point being filmed, at 2 m camera distance
LIGHTS = {"key": (-1.6, 1.3, 1.6, 90), "fill": (1.9, 0.1, 1.2, 26), "rim": (1.1, 1.0, -1.6, 130)}
BACKDROP = ((0.55, 0.78, 0.98), (0.030, 0.20, 0.60))  # bottom, top (linear)


def reset(width=1080, height=1920, samples=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
    scene = bpy.context.scene
    r = scene.render
    r.engine = "BLENDER_EEVEE"
    r.resolution_x, r.resolution_y, r.fps = width, height, FPS
    r.image_settings.file_format = "PNG"
    scene.eevee.taa_render_samples = samples
    scene.eevee.use_raytracing = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    backdrop()
    for name, color in (("key", (1.0, 0.94, 0.88)), ("fill", (0.80, 0.88, 1.0)), ("rim", (0.85, 0.92, 1.0))):
        area(name, (0, -2, 2), 1, 1, color, (0, 0, 1))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    return scene


def backdrop(bottom=BACKDROP[0], top=BACKDROP[1], ambient=0.42):
    """Screen-space gradient the camera sees; a separate soft grey-blue is what lights the set."""
    world = bpy.context.scene.world = bpy.data.worlds.new("backdrop")
    world.use_nodes = True
    nodes, link = world.node_tree.nodes, world.node_tree.links.new
    nodes.clear()
    coord, split = nodes.new("ShaderNodeTexCoord"), nodes.new("ShaderNodeSeparateXYZ")
    link(coord.outputs["Window"], split.inputs[0])
    ramp = nodes.new("ShaderNodeValToRGB")
    link(split.outputs["Y"], ramp.inputs[0])
    low, high = ramp.color_ramp.elements
    low.color, high.color = (*bottom, 1), (*top, 1)
    seen, lit = nodes.new("ShaderNodeBackground"), nodes.new("ShaderNodeBackground")
    link(ramp.outputs[0], seen.inputs[0])
    lit.inputs[0].default_value = (0.55, 0.62, 0.75, 1)
    lit.inputs[1].default_value = ambient
    ray, mix, out = nodes.new("ShaderNodeLightPath"), nodes.new("ShaderNodeMixShader"), nodes.new("ShaderNodeOutputWorld")
    link(ray.outputs["Is Camera Ray"], mix.inputs[0])
    link(lit.outputs[0], mix.inputs[1])
    link(seen.outputs[0], mix.inputs[2])
    link(mix.outputs[0], out.inputs[0])


def add(obj, parent=None):
    bpy.context.scene.collection.objects.link(obj)
    if parent:
        obj.parent = parent
    return obj


def aim(obj, pos, target):
    obj.location = pos
    obj.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()


def area(name, pos, energy, size, color, target):
    light = bpy.data.lights.new(name, "AREA")
    light.energy, light.size, light.color = energy, size, color
    obj = add(bpy.data.objects.new(name, light))
    aim(obj, pos, target)
    return obj


def relight(pos, target):
    """Carry the three lights round with the camera, so whatever it looks at is lit the same way."""
    forward = (Vector(target) - Vector(pos)).normalized()
    right = forward.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(forward)
    size = min(1.0, (Vector(target) - Vector(pos)).length / 2.0)  # close-ups get smaller, closer lights
    for name, (r, u, back, energy) in LIGHTS.items():
        light = bpy.data.objects[name]
        offset = (right * r + up * u - forward * back) * max(size, 0.25)
        aim(light, Vector(target) + offset, target)
        light.data.energy = energy * max(size, 0.25) ** 2
        light.data.size = max(size, 0.25) * (0.8 if name == "rim" else 1.6)


def look(pos, target, lens=70, fstop=4.0, focus=None, lift=0.07):
    """Place the shot camera and its lights. `focus` defaults to the target."""
    relight(pos, target)
    cam = bpy.context.scene.camera
    aim(cam, pos, target)
    cam.data.lens = lens
    cam.data.shift_y = -lift  # the subject sits above centre, leaving room for captions
    cam.data.clip_start = 0.005
    cam.data.dof.use_dof = fstop is not None
    if fstop is not None:
        cam.data.dof.aperture_fstop = fstop
        cam.data.dof.focus_distance = (Vector(focus or target) - Vector(pos)).length


# ---- time helpers: every animation is a pure function of time ----
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ramp(t, a, b):
    """0 before a, 1 after b, smooth between."""
    k = clamp((t - a) / (b - a)) if b > a else float(t >= b)
    return k * k * (3 - 2 * k)


def mix(a, b, k):
    if isinstance(a, (tuple, list, Vector)):
        return Vector(a).lerp(Vector(b), k)
    return a + (b - a) * k


def drift(t, amp=0.002):
    """Barely-there handheld motion so no frame is ever perfectly still."""
    return Vector((math.sin(t * 1.3) + 0.5 * math.sin(t * 2.9), math.sin(t * 1.7), 0.6 * math.sin(t * 0.9 + 1))) * amp
