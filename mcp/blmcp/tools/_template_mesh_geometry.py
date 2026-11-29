# SPDX-FileCopyrightText: 2026 Blender Authors
#
# SPDX-License-Identifier: GPL-3.0-or-later

# Inline the mesh geometry helpers: `_SHADE_AMBIENT`, `_COLOR_SINGLE`, `_Geometry`, `_material_color`,
# `_read_geometry`, `_read_colors` & `_shade`.

__all__ = ()

from typing import Any, NamedTuple

# Shading: the ambient part, the rest comes from a light near the viewer.
_SHADE_AMBIENT = 0.25
# The color (linear RGB) of faces without a color: no material, no color attribute.
_COLOR_SINGLE = (0.8, 0.8, 0.8)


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
    # Colors per corner (linear RGB), ``(N * 3, 3)`` float32, when read with a color type.
    colors: Any = None
    # The materials colored by (``MATERIAL``): name, ``color`` (linear RGB) & ``source``.
    materials: Any = None


def _material_color(material: Any) -> tuple[tuple[float, float, float], str]:
    """
    Return the color (linear RGB) of *material* and where it comes from.

    The base color of the shader connected to the material output when it's a value
    (``BASE_COLOR``), otherwise the viewport display color (``VIEWPORT``).
    """
    tree = material.node_tree
    # Without nodes (before Blender 5.0) the tree is kept but not used.
    if tree is not None and getattr(material, "use_nodes", True):
        output = tree.get_output_node('ALL')
        if output is not None and output.inputs["Surface"].is_linked:
            shader = output.inputs["Surface"].links[0].from_node
            for input_name in ("Base Color", "Color"):
                socket = shader.inputs.get(input_name)
                if socket is not None and not socket.is_linked and socket.type == 'RGBA':
                    return (tuple(float(v) for v in socket.default_value[:3]), "BASE_COLOR")  # type: ignore[return-value]
    return (tuple(float(v) for v in material.diffuse_color[:3]), "VIEWPORT")  # type: ignore[return-value]


def _read_geometry(obj: Any, color_type: str | None = None) -> _Geometry:
    """
    Read the evaluated meshes of *obj* and its visible mesh children (recursively).

    *color_type* also reads a color per corner: ``SINGLE`` (`_COLOR_SINGLE`), ``MATERIAL``
    (see `_material_color`) or ``ATTRIBUTE`` (the active color attribute), `_COLOR_SINGLE`
    where there is none.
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
    colors = []
    materials: dict[str, dict[str, Any]] = {}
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
            if color_type is not None:
                colors.append(_read_colors(ob, mesh, color_type, corner_verts, corners, materials))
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
    empty = np.zeros((0, 3), dtype=np.float32)
    return _Geometry(
        np.concatenate(positions).astype(np.float32) if positions else empty,
        np.concatenate(normals).astype(np.float32) if normals else empty,
        names,
        colors=None if color_type is None else (np.concatenate(colors).astype(np.float32) if colors else empty),
        materials=list(materials.values()) if color_type == 'MATERIAL' else None,
    )


def _read_colors(
        ob: Any,
        mesh: Any,
        color_type: str,
        corner_verts: Any,
        corners: Any,
        materials: dict[str, dict[str, Any]],
) -> Any:
    """
    Return the color (linear RGB) of each triangle corner of *mesh*, the evaluated mesh of *ob*.

    *corner_verts* & *corners* are the vertex and corner indices of the triangle corners,
    the materials colored by are added to *materials*.
    """
    import numpy as np  # pylint: disable=import-error

    count = len(corners)
    result = np.empty((count, 3), dtype=np.float32)
    result[:] = _COLOR_SINGLE
    if color_type == 'MATERIAL':
        slots = [slot.material for slot in ob.material_slots]
        if not slots:
            return result
        tri_count = count // 3
        material_index = np.empty(tri_count, dtype=np.int32)
        mesh.loop_triangles.foreach_get("material_index", material_index)
        # Out of range indices use the last slot, like Blender does.
        material_index = np.clip(material_index, 0, len(slots) - 1)
        palette = np.empty((len(slots), 3), dtype=np.float32)
        palette[:] = _COLOR_SINGLE
        used = set(np.unique(material_index).tolist())
        for index, material in enumerate(slots):
            # Only the materials of drawn faces are listed.
            if material is None or index not in used:
                continue
            color, source = _material_color(material)
            palette[index] = color
            materials.setdefault(material.name, {
                "name": material.name,
                "color": [round(v, 4) for v in color],
                "source": source,
            })
        result[:] = np.repeat(palette[material_index], 3, axis=0)
    elif color_type == 'ATTRIBUTE':
        attribute = mesh.color_attributes.active_color
        if attribute is None:
            return result
        values = np.empty(len(attribute.data) * 4, dtype=np.float32)
        attribute.data.foreach_get("color", values)
        values = values.reshape(-1, 4)[:, :3]
        result[:] = values[corner_verts if attribute.domain == 'POINT' else corners]
    return result


def _shade(
        geometry: _Geometry,
        right: list[float],
        up: list[float],
        color: Any,
) -> Any:
    """
    Return an RGBA color per corner of *color*, lit from near the viewer (above and left of it).

    *right* & *up* are the screen axes as unit vectors in the geometry's space,
    *color* is an RGB color or one per corner (``(N * 3, 3)``).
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
