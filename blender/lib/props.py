"""Reusable scene objects: water drops, tubes, balls, glass and glow materials."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Vector

from . import geometry, materials
from .studio import add, clamp


def glow(name, color, strength=3.0):
    return materials.pbr(name, color, 0.4, emission=color, strength=strength)


def water(name="water"):
    """Clear water: it refracts what is behind it and catches a highlight. A tinted, half-opaque drop reads as a pill."""
    return materials.pbr(name, (0.92, 0.97, 1.0), 0.02, transmission=1.0, ior=1.33, coat=1.0)


class Section:
    """A lathed solid that can be cut open: a wedge facing `facing` degrees (-90 is the usual camera side) is
    removed so the inside shows. `cut_mat` colours the two cut faces, which is what makes a wall read as a wall."""

    def __init__(self, name, profile, mat, cut_mat=None, facing=-90.0, parent=None, segments=72):
        self.profile, self.facing, self.segments, self.open_deg = list(profile), facing, segments, None
        self.mats = (mat, cut_mat or mat)
        self.obj = add(bpy.data.objects.new(name, bpy.data.meshes.new(name)), parent)
        self.cut(0.0)

    def cut(self, open_deg):
        """Open the wedge this wide."""
        open_deg = open_deg if open_deg >= 6 else 0.0  # a narrower slit only flashes the cut colour
        if open_deg == self.open_deg:
            return
        self.open_deg = open_deg
        verts, faces, is_cut = geometry.lathe(self.profile, math.radians(self.facing + open_deg / 2),
                                              math.radians(360.0 - open_deg), self.segments)
        mesh = self.obj.data
        mesh.clear_geometry()
        mesh.from_pydata(verts.tolist(), [], faces)
        if not mesh.materials:
            for mat in self.mats:
                mesh.materials.append(mat)
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=math.radians(35))
        for polygon, cut in zip(mesh.polygons, is_cut):
            polygon.material_index, polygon.use_smooth = int(cut), not cut


def xray(name="xray", color=(0.25, 0.65, 1.0), strength=1.4, fill=0.0):
    """Glassy ghost: clear face on, bright at the edges. fill is how solid it stays face on."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    nodes.clear()
    edge, sharp = nodes.new("ShaderNodeLayerWeight"), nodes.new("ShaderNodeMath")
    sharp.operation = "POWER"
    link(edge.outputs["Facing"], sharp.inputs[0])
    sharp.inputs[1].default_value = 1.25
    clear, lit = nodes.new("ShaderNodeBsdfTransparent"), nodes.new("ShaderNodeEmission")
    lit.inputs["Color"].default_value = (*color, 1)
    lit.inputs["Strength"].default_value = strength
    blend, out = nodes.new("ShaderNodeMixShader"), nodes.new("ShaderNodeOutputMaterial")
    solid = nodes.new("ShaderNodeMath")
    solid.operation = "MULTIPLY_ADD"
    link(sharp.outputs[0], solid.inputs[0])
    solid.inputs[1].default_value, solid.inputs[2].default_value = 1 - fill, fill
    link(solid.outputs[0], blend.inputs[0])
    link(clear.outputs[0], blend.inputs[1])
    link(lit.outputs[0], blend.inputs[2])
    link(blend.outputs[0], out.inputs[0])
    mat.surface_render_method = "BLENDED"
    return mat


def puff(name, color=(1.0, 1.0, 1.0), density=0.6, strength=0.8):
    """Soft vapour for a ball: thickest head on and fading to nothing at its rim, so it never reads as a bead."""
    mat = xray(name, color, strength)
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    edge = next(n for n in nodes if n.type == "LAYER_WEIGHT")
    core, fade = nodes.new("ShaderNodeMath"), nodes.new("ShaderNodeMath")
    core.operation, fade.operation = "SUBTRACT", "POWER"
    core.inputs[0].default_value = 1.0
    link(edge.outputs["Facing"], core.inputs[1])
    link(core.outputs[0], fade.inputs[0])
    fade.inputs[1].default_value = 1.6
    scale = nodes.new("ShaderNodeMath")
    scale.operation = "MULTIPLY"
    link(fade.outputs[0], scale.inputs[0])
    scale.inputs[1].default_value = density
    link(scale.outputs[0], next(n for n in nodes if n.type == "MIX_SHADER").inputs[0])
    return mat


def ball(name, radius, mat, pos=(0, 0, 0), detail=3):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=radius)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    mesh.shade_smooth()
    obj = add(bpy.data.objects.new(name, mesh))
    obj.location = pos
    return obj


def box(name, pos, size, mat, parent=None):
    """A cuboid `size` across (x, y, z) at `pos`."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    obj = add(bpy.data.objects.new(name, mesh), parent)
    obj.location, obj.scale = pos, size
    return obj


def tube(name, points, radius, mat):
    """A smooth pipe through `points`. Change `.data.bevel_depth` to squeeze it."""
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions, curve.bevel_depth, curve.bevel_resolution, curve.use_fill_caps = "3D", radius, 6, True
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for point, co in zip(spline.bezier_points, points):
        point.co = co
        point.handle_left_type = point.handle_right_type = "AUTO"
    curve.materials.append(mat)
    return add(bpy.data.objects.new(name, curve))


def along(points, k):
    """Position a fraction k of the way along a polyline."""
    points = [Vector(p) for p in points]
    lengths = [(b - a).length for a, b in zip(points, points[1:])]
    left = clamp(k) * sum(lengths)
    for (a, b), length in zip(zip(points, points[1:]), lengths):
        if left <= length:
            return a.lerp(b, left / max(length, 1e-9))
        left -= length
    return points[-1]


def droplets(name, spots, mat, sizes):
    """Beads sitting on a surface. spots = [(position, outward normal)]."""
    out = []
    for i, ((pos, normal), size) in enumerate(zip(spots, sizes)):
        bead = ball(f"{name}{i}", size, mat)
        bead.location = Vector(pos) + Vector(normal) * size * 0.35
        bead.rotation_euler = Vector(normal).to_track_quat("Z", "Y").to_euler()
        bead.scale = (1, 1.25, 0.6)
        out.append(bead)
    return out


def scatter(points, normals, facing, count, seed=3, spacing=0.008):
    """Pick well-spread surface spots that face the camera."""
    order = list(np.flatnonzero((normals @ np.array(facing)) > 0.75))
    random.Random(seed).shuffle(order)
    chosen = []
    for i in order:
        if all(np.linalg.norm(points[i] - points[j]) > spacing for j in chosen):
            chosen.append(i)
            if len(chosen) == count:
                break
    return [(Vector(points[i]), Vector(normals[i])) for i in chosen]
