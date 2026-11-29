# SPDX-FileCopyrightText: 2026 Blender Authors
#
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Tool-code for drawing a mesh object from several angles, returned as a PNG image.
"""

__all__ = (
    "ColorTypeName",
    "Params",
    "ProjectionName",
    "Result",
    "ViewName",
    "main",
)

from typing import Any, Literal, NamedTuple

# Placeholder types for Blender Python objects (no stubs available).
_Object = Any
# Placeholder for `numpy.ndarray` (numpy is only available in Blender).
_Array = Any

ViewName = Literal["FRONT", "BACK", "RIGHT", "LEFT", "TOP", "BOTTOM", "THREE_QUARTER"]
ProjectionName = Literal["PERSPECTIVE", "ORTHOGRAPHIC"]
ColorTypeName = Literal["SINGLE", "MATERIAL", "ATTRIBUTE"]


class Params(NamedTuple):
    name: str
    # View names or directions (from the object towards the viewer, in object space).
    views: list[Any]
    projection: str = "PERSPECTIVE"
    color_type: str = "MATERIAL"
    bounds_min: list[float] | None = None
    bounds_max: list[float] | None = None
    # Scene frames to draw, one row each.
    frames: list[int] | None = None
    size_limit_in_bytes: int = 0


class Result(NamedTuple):
    status: str
    image_base64: str | None = None
    image_width: int | None = None
    image_height: int | None = None
    projection: str | None = None
    color_type: str | None = None
    views: list[dict[str, Any]] | None = None
    objects: list[str] | None = None
    triangles: int | None = None
    materials: list[dict[str, Any]] | None = None
    frame: int | None = None
    frames: list[dict[str, Any]] | None = None
    bounds_min: list[float] | None = None
    bounds_max: list[float] | None = None
    message: str | None = None


# @include_begin: _template_image_downscale_to_size_limit.py
def _image_downscale_to_size_limit(
        tmpdir: str, filepath: str, size_limit_in_bytes: int, size_tolerance_in_bytes: int = 0,
        use_hidpi_downscale: bool = True,
) -> bytes:
    return b''
# @include_end


# @include_begin: _template_ortho_views.py
_IMAGE_SIZE_LIMIT_IN_BYTES = 0
_VIEW_AXES: dict[str, tuple[tuple[int, int], tuple[int, int]]] = {}


def _axis_label(axis_sign: tuple[int, int]) -> str:
    return ""


def _gpu_ensure() -> None:
    pass


def _gpu_state_save() -> tuple[Any, ...]:
    return ()


def _gpu_state_restore(state: tuple[Any, ...]) -> None:
    pass
# @include_end


# @include_begin: _template_mesh_geometry.py
class _Geometry(NamedTuple):
    positions: _Array
    normals: _Array
    objects: list[str]
    colors: _Array = None
    materials: Any = None


def _read_geometry(obj: _Object, color_type: str | None = None) -> _Geometry:
    return _Geometry(None, None, [])


def _shade(geometry: _Geometry, right: list[float], up: list[float], color: Any) -> _Array:
    return geometry.positions
# @include_end


# The direction of ``THREE_QUARTER`` (towards the viewer): in front, to the right and a little above.
_THREE_QUARTER = (1.0, -1.0, 0.6)
_VIEWS_MAX = 6
_FRAMES_MAX = 12
# The most panels (views times frames) in one image.
_PANELS_MAX = 24
# The field of view (radians) of a perspective view: a 50 mm lens on a 36 mm sensor, Blender's default.
_FIELD_OF_VIEW = 0.6911
# Room around the drawn geometry, as a fraction of its size.
_MARGIN = 0.06

# Image layout in pixels.
_PANEL_SIZE_MAX = 640
_IMAGE_WIDTH_MAX = 2400
_IMAGE_HEIGHT_MAX = 2400
_PANEL_GAP = 8
_PANEL_TITLE_HEIGHT = 28
_FONT_SIZE = 13

# Colors (RGB, 0-1).
_COLOR_BACKGROUND = (0.13, 0.13, 0.13)
_COLOR_TITLE = (0.85, 0.85, 0.85)


class _View(NamedTuple):
    """
    A view of the object: the screen axes and the direction towards the viewer, unit vectors in object space.
    """

    label: str
    right: tuple[float, float, float]
    up: tuple[float, float, float]
    direction: tuple[float, float, float]


class _Panel(NamedTuple):
    """
    A view drawn into the image at *x*, *y* (from the bottom left), *size* pixels square.
    """

    view: _View
    x: int
    y: int
    size: int
    title: str
    # Object space to eye space, eye space to clip space.
    view_matrix: Any
    projection_matrix: Any
    # ``ORTHOGRAPHIC``: object units per pixel. ``PERSPECTIVE``: the viewer's position.
    units_per_pixel: float | None
    eye: tuple[float, float, float] | None


def _normalize(v: Any) -> tuple[float, float, float]:
    length = sum(c * c for c in v) ** 0.5
    return (v[0] / length, v[1] / length, v[2] / length)


def _cross(a: Any, b: Any) -> tuple[float, float, float]:
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _view_from_direction(label: str, direction: Any) -> _View:
    """
    Return the view towards *direction*, its up axis as close to +Z as possible (+Y or -Y from above or below).
    """
    d = _normalize(direction)
    if abs(d[2]) > 0.999:
        # From above or below, like the numpad ``TOP`` and ``BOTTOM`` views.
        up_hint: tuple[float, float, float] = (0.0, 1.0 if d[2] > 0 else -1.0, 0.0)
    else:
        up_hint = (0.0, 0.0, 1.0)
    right = _normalize(_cross(up_hint, d))
    up = _cross(d, right)
    return _View(label, right, up, d)


def _parse_view(view: Any) -> _View | str:
    """
    Return the view named or pointed at by *view*, or an error message.
    """
    import math

    if isinstance(view, str):
        if view in _VIEW_AXES:
            right_axis, up_axis = _VIEW_AXES[view]
            right = tuple(float(right_axis[1]) if i == right_axis[0] else 0.0 for i in range(3))
            up = tuple(float(up_axis[1]) if i == up_axis[0] else 0.0 for i in range(3))
            return _View(view, right, up, _cross(right, up))  # type: ignore[arg-type]
        if view == "THREE_QUARTER":
            return _view_from_direction(view, _THREE_QUARTER)
        return "Unknown view {!r}, use one of {:s}, THREE_QUARTER or a direction [x, y, z]".format(
            view, ", ".join(_VIEW_AXES))
    if (
            not isinstance(view, (list, tuple)) or len(view) != 3 or
            not all(isinstance(v, (int, float)) and math.isfinite(v) for v in view)
    ):
        return "A view direction must be 3 finite numbers [x, y, z], got {!r}".format(view)
    if sum(float(v) ** 2 for v in view) < 1e-12:
        return "A view direction must not be zero"
    return _view_from_direction("[{:s}]".format(", ".join("{:g}".format(float(v)) for v in view)), view)


def _axis_or_vector(v: tuple[float, float, float]) -> str | list[float]:
    """
    Return *v* as an axis label (e.g. ``"+X"``) when it's along an axis, otherwise as a rounded vector.
    """
    for axis in range(3):
        if abs(abs(v[axis]) - 1.0) < 1e-6:
            # Defined by `_template_ortho_views.py`.
            return _axis_label((axis, 1 if v[axis] > 0 else -1))
    return [round(c, 4) for c in v]


def _view_matrix(view: _View, eye: Any) -> Any:
    """
    Return the matrix from object space to eye space, looking from *eye* along the view.
    """
    from mathutils import Matrix  # pylint: disable=import-error,no-name-in-module

    rows = []
    for axis in (view.right, view.up, view.direction):
        rows.append([axis[0], axis[1], axis[2], -sum(a * e for a, e in zip(axis, eye))])
    rows.append([0.0, 0.0, 0.0, 1.0])
    return Matrix(rows)


def _fit_panel(view: _View, points: _Array, x: int, y: int, size: int, perspective: bool) -> _Panel:
    """
    Return the panel showing all *points* (object space) in *view*.
    """
    import math

    import numpy as np  # pylint: disable=import-error
    from mathutils import Matrix  # pylint: disable=import-error,no-name-in-module

    basis = np.array([view.right, view.up, view.direction], dtype=np.float64)
    # Coordinates along the screen axes and towards the viewer.
    projected = points.astype(np.float64) @ basis.T
    lo = projected.min(axis=0)
    hi = projected.max(axis=0)
    center = (lo + hi) / 2.0
    extent = max(float(hi[0] - lo[0]), float(hi[1] - lo[1]), 1e-6) / 2.0
    depth_pad = max(float(hi[2] - lo[2]), extent) * 0.05 + 1e-6
    if not perspective:
        half = extent * (1.0 + _MARGIN)
        # The eye at the center of the screen, on the plane through the farthest point towards the viewer.
        eye_coords = (float(center[0]), float(center[1]), float(hi[2]) + depth_pad)
        near, far = 0.0, float(hi[2] - lo[2]) + 2.0 * depth_pad
        projection = Matrix((
            (1.0 / half, 0.0, 0.0, 0.0),
            (0.0, 1.0 / half, 0.0, 0.0),
            (0.0, 0.0, -2.0 / (far - near), -(far + near) / (far - near)),
            (0.0, 0.0, 0.0, 1.0),
        ))
        units_per_pixel: float | None = 2.0 * half / size
    else:
        tan_half = math.tan(_FIELD_OF_VIEW / 2.0) / (1.0 + _MARGIN)
        # The distance along the view direction from the center so every point is inside the frustum.
        offsets = np.abs(projected[:, :2] - center[:2]).max(axis=1)
        distance = float((projected[:, 2] + offsets / tan_half).max())
        # Keep the nearest point off the eye (a point at the center needs no distance to be in view).
        distance = max(distance, float(hi[2]) + 2.0 * depth_pad)
        eye_coords = (float(center[0]), float(center[1]), distance)
        depths = distance - projected[:, 2]
        far = float(depths.max()) + depth_pad
        near = max(float(depths.min()) - depth_pad, far * 1e-4)
        f = 1.0 / math.tan(_FIELD_OF_VIEW / 2.0)
        projection = Matrix((
            (f, 0.0, 0.0, 0.0),
            (0.0, f, 0.0, 0.0),
            (0.0, 0.0, (far + near) / (near - far), 2.0 * far * near / (near - far)),
            (0.0, 0.0, -1.0, 0.0),
        ))
        units_per_pixel = None
    eye = tuple(float(v) for v in basis.T @ np.array(eye_coords))
    return _Panel(
        view=view,
        x=x,
        y=y,
        size=size,
        title=view.label,
        view_matrix=_view_matrix(view, eye),
        projection_matrix=projection,
        units_per_pixel=units_per_pixel,
        eye=eye if perspective else None,  # type: ignore[arg-type]
    )


def _linear_to_srgb(rgb: _Array) -> _Array:
    import numpy as np  # pylint: disable=import-error

    rgb = np.clip(rgb, 0.0, 1.0)
    return np.where(rgb <= 0.0031308, rgb * 12.92, 1.055 * np.power(rgb, 1.0 / 2.4) - 0.055)


def _draw_panel(panel: _Panel, geometry: _Geometry) -> None:
    """
    Draw the geometry into the bound framebuffer, in the panel.
    """
    import gpu  # pylint: disable=import-error,no-name-in-module
    from gpu_extras.batch import batch_for_shader  # pylint: disable=import-error,no-name-in-module

    gpu.state.viewport_set(panel.x, panel.y, panel.size, panel.size)
    with gpu.matrix.push_pop(), gpu.matrix.push_pop_projection():
        gpu.matrix.load_matrix(panel.view_matrix)
        gpu.matrix.load_projection_matrix(panel.projection_matrix)
        gpu.state.depth_test_set('LESS_EQUAL')
        gpu.state.depth_mask_set(True)
        colors = _shade(geometry, list(panel.view.right), list(panel.view.up), geometry.colors)
        colors[:, :3] = _linear_to_srgb(colors[:, :3])
        shader = gpu.shader.from_builtin('SMOOTH_COLOR')
        batch = batch_for_shader(shader, 'TRIS', {"pos": geometry.positions, "color": colors})
        batch.draw(shader)
        gpu.state.depth_test_set('NONE')
        gpu.state.depth_mask_set(False)


def _draw_titles(panels: list[_Panel], image_size: tuple[int, int]) -> None:
    """
    Draw each panel's title above it, in image pixel space.
    """
    import blf  # pylint: disable=import-error,no-name-in-module
    import gpu  # pylint: disable=import-error,no-name-in-module
    from mathutils import Matrix  # pylint: disable=import-error,no-name-in-module

    image_width, image_height = image_size
    gpu.state.viewport_set(0, 0, image_width, image_height)
    with gpu.matrix.push_pop(), gpu.matrix.push_pop_projection():
        gpu.matrix.load_matrix(Matrix.Identity(4))
        gpu.matrix.load_projection_matrix(
            Matrix.Translation((-1.0, -1.0, 0.0)) @ Matrix.Diagonal((2.0 / image_width, 2.0 / image_height, 1.0, 1.0))
        )
        font_id = 0
        blf.size(font_id, _FONT_SIZE)
        blf.color(font_id, *_COLOR_TITLE, 1.0)
        for panel in panels:
            blf.position(font_id, panel.x + 8, panel.y + panel.size + 8, 0)
            blf.draw(font_id, panel.title)


def _render(rows: list[tuple[_Geometry, list[_Panel]]], image_size: tuple[int, int], filepath: str) -> None:
    """
    Draw the panels of all *rows*, each with its geometry, and write the image to *filepath* as a PNG.
    """
    import gpu  # pylint: disable=import-error,no-name-in-module
    import imbuf  # type: ignore[import-not-found]  # pylint: disable=import-error,no-name-in-module

    image_width, image_height = image_size
    # Restore the global GPU state afterwards, the UI draws with it.
    # Defined by `_template_ortho_views.py`.
    state = _gpu_state_save()
    offscreen = gpu.types.GPUOffScreen(image_width, image_height, format='RGBA8')
    try:
        with offscreen.bind():
            framebuffer = gpu.state.active_framebuffer_get()
            framebuffer.clear(color=(*_COLOR_BACKGROUND, 1.0), depth=1.0)
            for geometry, panels in rows:
                if len(geometry.positions):
                    for panel in panels:
                        _draw_panel(panel, geometry)
            _draw_titles([panel for _, panels in rows for panel in panels], image_size)
            pixels = framebuffer.read_color(0, 0, image_width, image_height, 4, 0, 'UBYTE')
    finally:
        offscreen.free()
        _gpu_state_restore(state)

    pixels.dimensions = image_width * image_height * 4
    im = imbuf.new((image_width, image_height))
    try:
        with im.with_buffer(write=True) as buf:
            buf.cast('B')[:] = bytes(pixels)
        imbuf.write(im, filepath=filepath)
    finally:
        im.free()


def _keep_in_bounds(geometry: _Geometry, bounds_min: list[float], bounds_max: list[float]) -> _Geometry:
    """
    Return the triangles of *geometry* with their center inside the bounds.
    """
    import numpy as np  # pylint: disable=import-error

    centers = geometry.positions.reshape(-1, 3, 3).mean(axis=1)
    inside = np.all((centers >= np.array(bounds_min)) & (centers <= np.array(bounds_max)), axis=1)
    corners = np.repeat(inside, 3)
    return geometry._replace(
        positions=geometry.positions[corners],
        normals=geometry.normals[corners],
        colors=geometry.colors[corners],
    )


# The data with animation that changing frames evaluates (`bpy.data` collections).
_ANIMATED_DATA = (
    "objects", "meshes", "shape_keys", "materials", "armatures", "curves", "lattices", "metaballs",
    "hair_curves", "pointclouds", "volumes", "grease_pencils", "cameras", "lights", "worlds",
    "node_groups", "textures", "particles", "speakers", "scenes",
)


def _animated_paths(anim: Any) -> set[str]:
    """
    Return the data paths animated by the action and the NLA strips of *anim* (animation data).
    """
    from bpy_extras import anim_utils  # pylint: disable=import-error

    pairs = [(anim.action, anim.action_slot)]
    strips = [strip for track in anim.nla_tracks for strip in track.strips]
    while strips:
        strip = strips.pop()
        pairs.append((strip.action, strip.action_slot))
        strips.extend(strip.strips)
    paths: set[str] = set()
    for action, slot in pairs:
        if action is None or slot is None:
            continue
        channelbag = anim_utils.action_get_channelbag_for_slot(action, slot)
        if channelbag is not None:
            paths.update(fcurve.data_path for fcurve in channelbag.fcurves)
    return paths


def _split_path(data_path: str) -> tuple[str, str, bool]:
    """
    Split *data_path* into the path of its owner, the property and whether it's an ID property.
    """
    if data_path.endswith('"]'):
        owner, _, key = data_path[:-2].rpartition('["')
        return owner, key, True
    owner, _, name = data_path.rpartition(".")
    return owner, name, False


def _animated_values_save() -> list[tuple[Any, str, Any]]:
    """
    Return the current values of all animated properties, to restore them after changing frames.

    Changing frames evaluates the animation, overwriting values changed without a keyframe
    (e.g. a bone posed but not keyed): `_animated_values_restore` writes them back.
    """
    import bpy  # pylint: disable=import-error,no-name-in-module

    saved = []
    for collection_name in _ANIMATED_DATA:
        for id_data in getattr(bpy.data, collection_name, ()):
            anim = getattr(id_data, "animation_data", None)
            if anim is None:
                continue
            for data_path in sorted(_animated_paths(anim)):
                try:
                    value = id_data.path_resolve(data_path)
                except ValueError:
                    continue
                if hasattr(value, "__len__") and not isinstance(value, str):
                    value = tuple(value)
                saved.append((id_data, data_path, value))
    return saved


def _animated_values_restore(saved: list[tuple[Any, str, Any]]) -> None:
    """
    Write back the values returned by `_animated_values_save`.
    """
    for id_data, data_path, value in saved:
        owner_path, name, is_id_property = _split_path(data_path)
        try:
            owner = id_data.path_resolve(owner_path) if owner_path else id_data
            if is_id_property:
                owner[name] = value
            else:
                setattr(owner, name, value)
        except (AttributeError, KeyError, TypeError, ValueError):
            pass


def main(params: Params) -> Result:
    import base64
    import math
    import os
    import struct
    import tempfile

    import bpy  # pylint: disable=import-error,no-name-in-module
    import numpy as np  # pylint: disable=import-error

    obj = bpy.data.objects.get(params.name)
    if obj is None:
        return Result(status="error", message="Object {!r} not found".format(params.name))
    if obj.type != 'MESH':
        return Result(status="error", message="Object {!r} is a {:s}, not a mesh".format(obj.name, obj.type))
    if params.projection not in ("PERSPECTIVE", "ORTHOGRAPHIC"):
        return Result(status="error", message="Unknown projection {!r}, use PERSPECTIVE or ORTHOGRAPHIC".format(
            params.projection))
    if params.color_type not in ("SINGLE", "MATERIAL", "ATTRIBUTE"):
        return Result(status="error", message="Unknown color_type {!r}, use SINGLE, MATERIAL or ATTRIBUTE".format(
            params.color_type))
    views: list[_View] = []
    for view_or_direction in params.views:
        view = _parse_view(view_or_direction)
        if isinstance(view, str):
            return Result(status="error", message=view)
        if all(v.label != view.label for v in views):
            views.append(view)
    if not views:
        return Result(status="error", message="At least one view is required")
    if len(views) > _VIEWS_MAX:
        return Result(status="error", message="At most {:d} views, got {:d}".format(_VIEWS_MAX, len(views)))
    if (params.bounds_min is None) != (params.bounds_max is None):
        return Result(status="error", message="Pass both bounds_min and bounds_max, or neither")
    for bounds in (params.bounds_min, params.bounds_max):
        if bounds is not None and (len(bounds) != 3 or not all(math.isfinite(v) for v in bounds)):
            return Result(status="error", message="bounds_min and bounds_max must be 3 finite numbers (X, Y, Z)")

    frames: list[int] | None = None
    if params.frames is not None:
        if not all(isinstance(f, int) and not isinstance(f, bool) for f in params.frames):
            return Result(status="error", message="frames must be whole numbers, got {!r}".format(params.frames))
        frames = list(dict.fromkeys(params.frames))
        if not frames:
            return Result(status="error", message="Pass at least one frame, or leave frames out")
        if len(frames) > _FRAMES_MAX:
            return Result(status="error", message="At most {:d} frames, got {:d}".format(_FRAMES_MAX, len(frames)))
        if len(frames) * len(views) > _PANELS_MAX:
            return Result(status="error", message="At most {:d} panels (views times frames), got {:d}".format(
                _PANELS_MAX, len(frames) * len(views)))

    scene = bpy.context.scene
    if frames is None:
        geometries = [_read_geometry(obj, params.color_type)]
    else:
        frame_orig, subframe_orig = scene.frame_current, scene.frame_subframe
        animated_values = _animated_values_save()
        geometries = []
        try:
            for frame in frames:
                scene.frame_set(frame)
                geometries.append(_read_geometry(obj, params.color_type))
        finally:
            scene.frame_set(frame_orig, subframe=subframe_orig)
            _animated_values_restore(animated_values)
    if not any(len(geometry.positions) for geometry in geometries):
        return Result(status="error", message="Object {!r} has no faces to draw".format(obj.name))
    if params.bounds_min is not None and params.bounds_max is not None:
        bounds_min = [min(a, b) for a, b in zip(params.bounds_min, params.bounds_max)]
        bounds_max = [max(a, b) for a, b in zip(params.bounds_min, params.bounds_max)]
        geometries = [_keep_in_bounds(geometry, bounds_min, bounds_max) for geometry in geometries]
        if not any(len(geometry.positions) for geometry in geometries):
            return Result(status="error", message="No faces of {!r} inside the bounds".format(obj.name))
    # Every frame is seen from the same place, the movement shows.
    points = np.concatenate([geometry.positions for geometry in geometries])
    if params.bounds_min is None:
        bounds_min = [float(v) for v in points.min(axis=0)]
        bounds_max = [float(v) for v in points.max(axis=0)]

    perspective = params.projection == "PERSPECTIVE"
    columns = len(views)
    row_count = len(geometries)
    size = min(
        _PANEL_SIZE_MAX,
        (_IMAGE_WIDTH_MAX - _PANEL_GAP * (columns - 1)) // columns,
        (_IMAGE_HEIGHT_MAX - _PANEL_GAP * (row_count - 1)) // row_count - _PANEL_TITLE_HEIGHT,
    )
    row_height = size + _PANEL_TITLE_HEIGHT
    image_size = (columns * size + (columns - 1) * _PANEL_GAP, row_count * row_height + (row_count - 1) * _PANEL_GAP)
    first_row = [
        _fit_panel(view, points, i * (size + _PANEL_GAP), 0, size, perspective)
        for i, view in enumerate(views)
    ]
    rows = []
    row_ys = []
    for i, geometry in enumerate(geometries):
        # The first frame at the top.
        y = (row_count - 1 - i) * (row_height + _PANEL_GAP)
        row_ys.append(y)
        rows.append((geometry, [
            panel._replace(
                y=y, title=panel.title if frames is None else "{:s}  frame {:d}".format(panel.title, frames[i]),
            )
            for panel in first_row
        ]))

    # Defined by `_template_ortho_views.py`.
    _gpu_ensure()
    with tempfile.TemporaryDirectory(prefix="blmcp_object_views_") as tmpdir:
        filepath = os.path.join(tmpdir, "object_views.png")
        _render(rows, image_size, filepath)
        size_limit = params.size_limit_in_bytes if params.size_limit_in_bytes > 0 else _IMAGE_SIZE_LIMIT_IN_BYTES
        # Defined by `_template_image_downscale_to_size_limit.py`.
        image_data = _image_downscale_to_size_limit(
            tmpdir, filepath, size_limit_in_bytes=size_limit, use_hidpi_downscale=False,
        )

    # The returned image may have been downscaled to fit the size limit (its size is in the PNG header),
    # scale the layout to match.
    image_width, image_height = struct.unpack(">II", image_data[16:24])
    scale = image_width / image_size[0]
    view_infos = []
    for panel in rows[0][1]:
        info: dict[str, Any] = {
            "view": panel.view.label,
            "direction": _axis_or_vector(panel.view.direction),
            "right": _axis_or_vector(panel.view.right),
            "up": _axis_or_vector(panel.view.up),
            "rect": [round(v * scale) for v in (panel.x, panel.y, panel.size, panel.size)],
        }
        if panel.units_per_pixel is not None:
            info["units_per_pixel"] = round(panel.units_per_pixel / scale, 8)
        if panel.eye is not None:
            info["eye"] = [round(v, 4) for v in panel.eye]
        view_infos.append(info)
    objects = list(dict.fromkeys(name for geometry in geometries for name in geometry.objects))
    materials = None
    if params.color_type == "MATERIAL":
        materials = list({
            material["name"]: material for geometry in geometries for material in geometry.materials
        }.values())
    return Result(
        status="ok",
        image_base64=base64.b64encode(image_data).decode("ascii"),
        image_width=image_width,
        image_height=image_height,
        projection=params.projection,
        color_type=params.color_type,
        views=view_infos,
        objects=objects,
        triangles=len(geometries[0].positions) // 3 if frames is None else None,
        materials=materials,
        frame=scene.frame_current,
        frames=None if frames is None else [
            {"frame": frame, "y": round(y * scale), "triangles": len(geometry.positions) // 3}
            for frame, y, geometry in zip(frames, row_ys, geometries)
        ],
        bounds_min=[round(v, 6) for v in bounds_min],
        bounds_max=[round(v, 6) for v in bounds_max],
    )
