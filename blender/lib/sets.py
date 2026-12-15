"""Places for a subject to be in. The reference Shorts are always somewhere (a library, an airport gate); a bare
gradient reads as a void. Sets are real geometry behind the subject, so the shallow depth of field has something to blur."""
import math

import bpy

from . import materials, props


def tiles(name, color, wall_size, grout=(0.80, 0.78, 0.72), tile=0.075):
    """Glossy ceramic tiles on a wall `wall_size` = (width, height) metres: a brick texture drives colour (a little
    variation per tile) and the grout lines. The wall is a thin box facing -y, so the texture is turned into its x-z plane."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    coord, mapping, brick = nodes.new("ShaderNodeTexCoord"), nodes.new("ShaderNodeMapping"), nodes.new("ShaderNodeTexBrick")
    link(coord.outputs["Object"], mapping.inputs[0])
    mapping.inputs["Rotation"].default_value = (math.pi / 2, 0, 0)
    mapping.inputs["Scale"].default_value = (wall_size[0] / tile, 1.0, wall_size[1] / tile)
    link(mapping.outputs[0], brick.inputs["Vector"])
    brick.offset, brick.squash = 0.0, 1.0
    brick.inputs["Color1"].default_value = (*color, 1)
    brick.inputs["Color2"].default_value = (*(c * 0.88 for c in color), 1)
    brick.inputs["Mortar"].default_value = (*grout, 1)
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.03
    brick.inputs["Brick Width"].default_value, brick.inputs["Row Height"].default_value = 1.0, 1.0
    link(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.18
    bsdf.inputs["Coat Weight"].default_value = 0.5
    return mat


def jar(name, x, z, mat, lid, height=0.075, radius=0.026, y=0.50):
    props.Section(name, [(0, 0), (radius, 0), (radius, height), (radius * 0.8, height * 1.02), (0, height * 1.02)],
                  mat).obj.location = (x, y, z)
    props.Section(name + "_lid", [(0, 0), (radius * 0.85, 0), (radius * 0.85, 0.012), (0, 0.014)],
                  lid).obj.location = (x, y, z + height * 1.02)


def kitchen(top=-0.040, wall=0.55):
    """Wooden counter under the subject and a tiled wall `wall` metres behind it, with a shelf of jars and hanging tools.
    `top` is the counter's surface height; the subject's stove sits on it."""
    wood = materials.pbr("counter", (0.26, 0.15, 0.07), 0.45, coat=0.2)
    tile = tiles("wall_tile", (0.10, 0.42, 0.47), (4.0, 1.4))
    steel = materials.pbr("tool_steel", (0.7, 0.72, 0.75), 0.3, metal=1.0)
    props.box("counter", (0, 0.1, top - 0.03), (4.0, 1.7, 0.06), wood)
    props.box("backsplash", (0, wall, top + 0.7), (4.0, 0.04, 1.4), tile)
    props.box("shelf", (0.0, wall - 0.07, top + 0.42), (1.6, 0.14, 0.025), wood)
    jars = [(-0.34, (0.9, 0.78, 0.5)), (-0.14, (0.8, 0.25, 0.1)), (0.08, (0.95, 0.9, 0.8)), (0.30, (0.45, 0.6, 0.25))]
    for i, (x, color) in enumerate(jars):
        jar(f"jar{i}", x, top + 0.4325, materials.pbr(f"jar{i}", color, 0.25), steel)
    rail_z = top + 0.88
    props.box("rail", (0.0, wall - 0.04, rail_z), (1.3, 0.012, 0.012), steel)
    for i, x in enumerate((-0.45, -0.2, 0.1, 0.38)):  # ladle, whisk, spatula, spoon: simple hanging shapes
        length = 0.2 + 0.04 * (i % 3)
        props.tube(f"tool{i}", [(x, wall - 0.05, rail_z), (x, wall - 0.05, rail_z - length * 0.7),
                                (x, wall - 0.05, rail_z - length)], 0.006, steel)
        props.Section(f"tool_head{i}", [(0, 0), (0.026, 0.006), (0.028, 0.02), (0.012, 0.034), (0, 0.036)],
                      steel).obj.location = (x, wall - 0.05, rail_z - length - 0.034)
