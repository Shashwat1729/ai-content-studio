"""Small material factory."""
import bpy


def pbr(name, color, rough=0.5, *, metal=0.0, emission=None, strength=0.0, transmission=0.0, ior=1.45, alpha=1.0,
        subsurface=0.0, coat=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    values = {"Base Color": (*color, 1), "Roughness": rough, "Metallic": metal, "Transmission Weight": transmission,
              "IOR": ior, "Alpha": alpha, "Subsurface Weight": subsurface, "Coat Weight": coat}
    if emission:
        values["Emission Color"], values["Emission Strength"] = (*emission, 1), strength
    for key, value in values.items():
        bsdf.inputs[key].default_value = value
    if subsurface:
        bsdf.inputs["Subsurface Scale"].default_value = 0.01
    if transmission:
        mat.use_raytrace_refraction = True
    if alpha < 1:
        mat.surface_render_method = "BLENDED"
    return mat


def principled(tree):
    """[(node tree, Principled BSDF)] including ones nested in node groups, which is where skin shaders live."""
    found = []
    for node in tree.nodes:
        if node.type == "BSDF_PRINCIPLED":
            found.append((tree, node))
        elif node.type == "GROUP" and node.node_tree:
            found += principled(node.node_tree)
    return found


def patch_color(tree, bsdf, color, factor=1.0):
    """Multiply `color` over whatever already feeds Base Color. Returns the mix node so callers can animate it."""
    socket = bsdf.inputs["Base Color"]
    multiply = tree.nodes.new("ShaderNodeMix")
    multiply.data_type, multiply.blend_type = "RGBA", "MULTIPLY"
    multiply.inputs["Factor"].default_value = factor
    a, b = [i for i in multiply.inputs if i.type == "RGBA"]
    b.default_value = (*color, 1)
    if socket.is_linked:
        tree.links.new(socket.links[0].from_socket, a)
    else:
        a.default_value = socket.default_value
    tree.links.new(next(o for o in multiply.outputs if o.type == "RGBA"), socket)
    return multiply
