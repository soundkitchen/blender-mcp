# SPDX-FileCopyrightText: 2026 Blender Authors
#
# SPDX-License-Identifier: GPL-3.0-or-later

# Inline the mesh geometry helpers: `_SHADE_AMBIENT`, `_Geometry`, `_read_geometry` & `_shade`.

__all__ = ()

from typing import Any, NamedTuple

# Shading: the ambient part, the rest comes from a light near the viewer.
_SHADE_AMBIENT = 0.25


class _Geometry(NamedTuple):
    """
    The evaluated triangles of the object and its mesh children, in the object's space.
    """

    # Triangle corners, ``(N * 3, 3)`` float32.
    positions: Any
    # Normals per corner, ``(N * 3, 3)`` float32.
    normals: Any
    # Names of the drawn objects.
    objects: list[str]


def _read_geometry(obj: Any) -> _Geometry:
    """
    Read the evaluated meshes of *obj* and its visible mesh children (recursively).
    """
    import bpy  # pylint: disable=import-error,no-name-in-module
    import numpy as np  # pylint: disable=import-error

    depsgraph = bpy.context.evaluated_depsgraph_get()
    obj_eval = obj.evaluated_get(depsgraph)
    world_to_object = obj_eval.matrix_world.inverted()
    objects = [obj] + [
        child for child in obj.children_recursive
        if child.type == 'MESH' and child.visible_get()
    ]
    positions = []
    normals = []
    names = []
    for ob in objects:
        ob_eval = ob.evaluated_get(depsgraph)
        matrix = world_to_object @ ob_eval.matrix_world
        normal_matrix = matrix.to_3x3().inverted_safe().transposed()
        mesh = ob_eval.to_mesh()
        try:
            mesh.calc_loop_triangles()
            tri_count = len(mesh.loop_triangles)
            if tri_count == 0:
                continue
            co = np.empty(len(mesh.vertices) * 3, dtype=np.float32)
            mesh.vertices.foreach_get("co", co)
            corner_verts = np.empty(tri_count * 3, dtype=np.int32)
            mesh.loop_triangles.foreach_get("vertices", corner_verts)
            corners = np.empty(tri_count * 3, dtype=np.int32)
            mesh.loop_triangles.foreach_get("loops", corners)
            corner_normals = np.empty(len(mesh.corner_normals) * 3, dtype=np.float32)
            mesh.corner_normals.foreach_get("vector", corner_normals)
        finally:
            ob_eval.to_mesh_clear()
        m = np.array(matrix, dtype=np.float32)
        n = np.array(normal_matrix, dtype=np.float32)
        tri_co = co.reshape(-1, 3)[corner_verts]
        positions.append(tri_co @ m[:3, :3].T + m[:3, 3])
        tri_normals = corner_normals.reshape(-1, 3)[corners] @ n.T
        lengths = np.linalg.norm(tri_normals, axis=1, keepdims=True)
        normals.append(tri_normals / np.maximum(lengths, 1e-12))
        names.append(ob.name)
    if not positions:
        return _Geometry(np.zeros((0, 3), dtype=np.float32), np.zeros((0, 3), dtype=np.float32), names)
    return _Geometry(
        np.concatenate(positions).astype(np.float32),
        np.concatenate(normals).astype(np.float32),
        names,
    )


def _shade(
        geometry: _Geometry,
        right: list[float],
        up: list[float],
        color: tuple[float, float, float],
) -> Any:
    """
    Return an RGBA color per corner of *color*, lit from near the viewer (above and left of it).

    *right* & *up* are the screen axes as unit vectors in the geometry's space.
    """
    import numpy as np  # pylint: disable=import-error

    right_vec = np.array(right, dtype=np.float64)
    up_vec = np.array(up, dtype=np.float64)
    toward_viewer = np.cross(right_vec, up_vec)
    light = toward_viewer + 0.6 * up_vec - 0.4 * right_vec
    light = light / np.linalg.norm(light)
    # Both sides are lit: normals of mirrored or open parts may point away.
    intensity = _SHADE_AMBIENT + (1.0 - _SHADE_AMBIENT) * np.abs(geometry.normals @ light.astype(np.float32))
    colors = np.empty((len(geometry.positions), 4), dtype=np.float32)
    colors[:, :3] = intensity[:, None] * np.array(color, dtype=np.float32)
    colors[:, 3] = 1.0
    return colors
