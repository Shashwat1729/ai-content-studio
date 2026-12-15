"""Mesh maths with no Blender in it, so it can be unit tested."""
import numpy as np


def lathe(profile, start, sweep, segments=64):
    """Revolve a closed (radius, height) outline, listed counter-clockwise, about the Z axis.

    A sweep under a full turn leaves a wedge open and closes both sides with the outline itself: a cutaway.
    Returns (vertices, faces, is_cut), with is_cut true for those two faces. Angles are in radians."""
    full = sweep >= 2 * np.pi - 1e-6
    angles = start + np.arange(segments if full else segments + 1) * (min(sweep, 2 * np.pi) / segments)
    verts, ring = [], []
    for r, z in profile:
        if r <= 1e-9:  # on the axis every angle is the same point
            ring.append([len(verts)] * len(angles))
            verts.append((0.0, 0.0, z))
        else:
            ring.append(list(range(len(verts), len(verts) + len(angles))))
            verts.extend((r * np.cos(a), r * np.sin(a), z) for a in angles)
    faces = []
    for i, here in enumerate(ring):
        above = ring[(i + 1) % len(ring)]
        for k in range(segments):
            after = (k + 1) % len(angles)
            face = list(dict.fromkeys((here[k], here[after], above[after], above[k])))
            if len(face) > 2:  # an edge lying on the axis sweeps out nothing
                faces.append(face)
    is_cut = [False] * len(faces)
    if not full:
        faces += [[r[0] for r in ring], [r[-1] for r in ring][::-1]]
        is_cut += [True, True]
    return np.array(verts), faces, is_cut
