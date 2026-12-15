"""Macro hand: the posed body baked at high resolution, with water wrinkles as a shape key (real geometry)."""
import bmesh
import bpy
import numpy as np
from mathutils import Vector

from . import materials

FINGERS = range(1, 6)


class Hand:
    def __init__(self, person, side="R", levels=3, depth=0.0011, pitch=0.0026):
        smooth = person.body.modifiers["smooth"]
        previous, smooth.levels = smooth.levels, levels
        graph = bpy.context.evaluated_depsgraph_get()
        mesh = bpy.data.meshes.new_from_object(person.body.evaluated_get(graph), depsgraph=graph)
        smooth.levels = previous
        mesh.transform(person.body.matrix_world)
        self.obj = bpy.data.objects.new(f"hand.{side}", mesh)
        bpy.context.scene.collection.objects.link(self.obj)
        # a macro shot shows the arm only: the rest of the person would sit between it and the camera
        for part in [person.body, *person.body.children, *person.rig.children]:
            part.hide_render = part.hide_viewport = True
        elbow = person.bone(f"lowerarm01.{side}")
        hand_end = person.bone(f"finger3-3.{side}", tail=True)
        axis = (hand_end - elbow).normalized()
        cut = bmesh.new()
        cut.from_mesh(mesh)
        far = []
        for v in cut.verts:
            along_arm = (v.co - elbow).dot(axis)
            if along_arm < 0 or (v.co - elbow - axis * along_arm).length > 0.11:
                far.append(v)
        bmesh.ops.delete(cut, geom=far, context="VERTS")
        cut.to_mesh(mesh)
        cut.free()

        co = np.empty(len(mesh.vertices) * 3, np.float32)
        mesh.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        normals = np.empty_like(co).ravel()
        mesh.vertex_normals.foreach_get("vector", normals)
        normals = normals.reshape(-1, 3)

        # one centre line per fingertip (middle joint to tip)
        lines = [(np.array(person.bone(f"finger{f}-2.{side}")), np.array(person.bone(f"finger{f}-3.{side}", tail=True)))
                 for f in FINGERS]
        dist = np.empty((len(co), len(lines)))
        along = np.empty_like(dist)
        for i, (head, tail) in enumerate(lines):
            axis = tail - head
            length = np.linalg.norm(axis)
            axis /= length
            t = (co - head) @ axis
            along[:, i] = t / length
            dist[:, i] = np.linalg.norm(co - head - np.clip(t, 0, length)[:, None] * axis, axis=1)
        finger = dist.argmin(1)
        rows = np.arange(len(co))
        dist, along = dist[rows, finger], along[rows, finger]

        # the side a nail faces is the back of that finger; the pad is opposite
        nail_slots = [i for i, s in enumerate(self.obj.material_slots) if "fingernails" in s.material.name]
        backs = np.zeros((len(lines), 3))
        for face in mesh.polygons:
            if face.material_index in nail_slots:
                v = face.vertices[0]
                if dist[v] < 0.02:
                    backs[finger[v]] += np.array(face.normal) * face.area
        overall = backs.sum(0) / np.linalg.norm(backs.sum(0))
        backs = np.array([b / np.linalg.norm(b) if np.linalg.norm(b) > 1e-9 else overall for b in backs])
        self.pad = Vector(-overall)
        self.tips = [Vector(tail) for _, tail in lines]

        def step(x, a, b):
            k = np.clip((x - a) / (b - a), 0, 1)
            return k * k * (3 - 2 * k)

        facing = -(normals * backs[finger]).sum(1)
        mask = step(facing, -0.35, 0.35) * step(along, 0.30, 0.60) * step(-dist, -0.016, -0.012)
        for slot in nail_slots:
            for face in mesh.polygons:
                if face.material_index == slot:
                    mask[list(face.vertices)] = 0

        # grooves run along the finger: count them round the circumference
        crease = np.zeros(len(co))
        for i, (head, tail) in enumerate(lines):
            chosen = np.flatnonzero((finger == i) & (mask > 0))
            if not len(chosen):
                continue
            axis = (tail - head) / np.linalg.norm(tail - head)
            u = np.cross(axis, backs[i])
            u /= np.linalg.norm(u)
            v = np.cross(axis, u)
            d = co[chosen] - head
            angle, t = np.arctan2(d @ v, d @ u), d @ axis
            around = angle * np.linalg.norm(d - t[:, None] * axis, axis=1)  # arc length
            wobble = 0.55 * np.sin(t * 700 + i) + 0.35 * np.sin(t * 1500 + around * 500)
            ridge = np.abs(np.sin(np.pi * around / pitch + wobble))
            crease[chosen] = (1 - ridge) ** 3
        crease *= mask
        print(f"HAND {len(co)} verts, {int((mask > 0.5).sum())} on pads")

        offset = normals * ((0.35 * mask - crease) * depth)[:, None]
        self.obj.shape_key_add(name="Basis", from_mix=False)
        self.wet = self.obj.shape_key_add(name="wet", from_mix=False)
        self.wet.data.foreach_set("co", (co + offset).astype(np.float32).ravel())

        swell = step(along, 0.15, 0.7) * step(-dist, -0.018, -0.012)  # the whole fingertip, for "soaked up water"
        self.swelled = self.obj.shape_key_add(name="swell", from_mix=False)
        self.swelled.slider_min = -1.0  # negative: the fingertip shrinks
        self.swelled.data.foreach_set("co", (co + normals * (swell * 0.0038)[:, None]).astype(np.float32).ravel())
        self.co, self.normals, self.mask = co, normals, mask

        # the little finger and the little-finger half of the ring finger are not served by the median nerve
        ring = (lines[3][1] - lines[3][0]) / np.linalg.norm(lines[3][1] - lines[3][0])
        towards_little = lines[4][0] - lines[3][0]
        towards_little -= ring * (towards_little @ ring)  # sideways only: the little finger's joints sit lower
        towards_little /= np.linalg.norm(towards_little)
        sideways = (co - lines[3][0]) @ towards_little
        middle = np.median(sideways[(finger == 3) & (mask > 0.5)])  # of the skin itself: the bone is off centre
        other_nerve = (finger == 4) | ((finger == 3) & (sideways > middle))
        self.spared = self.obj.shape_key_add(name="ulnar", from_mix=False)
        self.spared.data.foreach_set("co", (co + offset * other_nerve[:, None]).astype(np.float32).ravel())
        for name, values in (("crease", crease), ("crease_ulnar", crease * other_nerve)):
            mesh.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", values.astype(np.float32))
        done = set()
        for slot in self.obj.material_slots:
            for tree, bsdf in materials.principled(slot.material.node_tree):
                if tree in done:
                    continue
                done.add(tree)
                crease_at, ulnar_at = (tree.nodes.new("ShaderNodeAttribute") for _ in range(2))
                crease_at.attribute_name, ulnar_at.attribute_name = "crease", "crease_ulnar"
                # amounts are read from each object, so copies sharing these materials can differ
                shade = materials.patch_color(tree, bsdf, (0.55, 0.36, 0.34))
                both = tree.nodes.new("ShaderNodeMath")
                tree.links.new(self._times(tree, crease_at, "wet_amount"), both.inputs[0])
                tree.links.new(self._times(tree, ulnar_at, "ulnar_amount"), both.inputs[1])
                tree.links.new(both.outputs[0], shade.inputs["Factor"])
        self.set(0.0)

    @staticmethod
    def _times(tree, attribute, prop):
        source, product = tree.nodes.new("ShaderNodeAttribute"), tree.nodes.new("ShaderNodeMath")
        source.attribute_type, source.attribute_name, product.operation = "OBJECT", prop, "MULTIPLY"
        tree.links.new(attribute.outputs["Fac"], product.inputs[0])
        tree.links.new(source.outputs["Fac"], product.inputs[1])
        return product.outputs[0]

    def set(self, amount, swell=0.0, ulnar=0.0):
        """amount wrinkles every finger; ulnar only the fingers the median nerve does not serve."""
        self.swelled.value = swell
        self.spared.value = ulnar
        self.obj["ulnar_amount"] = float(ulnar)
        self.wet.value = amount
        self.obj["wet_amount"] = float(amount)
        self.obj.update_tag()
