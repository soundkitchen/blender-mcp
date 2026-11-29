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
# The field of view (radians) of a perspective view: a 50 mm lens on a 36 mm sensor, Blender's default.
_FIELD_OF_VIEW = 0.6911
# Room around the drawn geometry, as a fraction of its size.
_MARGIN = 0.06

# Image layout in pixels.
_PANEL_SIZE_MAX = 640
_IMAGE_WIDTH_MAX = 2400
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
    Draw each panel's view above it, in image pixel space.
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
            blf.draw(font_id, panel.view.label)


def _render(geometry: _Geometry, panels: list[_Panel], image_size: tuple[int, int], filepath: str) -> None:
    """
    Draw all panels and write the image to *filepath* as a PNG.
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
            for panel in panels:
                _draw_panel(panel, geometry)
            _draw_titles(panels, image_size)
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


def main(params: Params) -> Result:
    import base64
    import math
    import os
    import struct
    import tempfile

    import bpy  # pylint: disable=import-error,no-name-in-module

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

    geometry = _read_geometry(obj, params.color_type)
    if not len(geometry.positions):
        return Result(status="error", message="Object {!r} has no faces to draw".format(obj.name))
    if params.bounds_min is not None and params.bounds_max is not None:
        bounds_min = [min(a, b) for a, b in zip(params.bounds_min, params.bounds_max)]
        bounds_max = [max(a, b) for a, b in zip(params.bounds_min, params.bounds_max)]
        geometry = _keep_in_bounds(geometry, bounds_min, bounds_max)
        if not len(geometry.positions):
            return Result(status="error", message="No faces of {!r} inside the bounds".format(obj.name))
    else:
        bounds_min = [float(v) for v in geometry.positions.min(axis=0)]
        bounds_max = [float(v) for v in geometry.positions.max(axis=0)]

    perspective = params.projection == "PERSPECTIVE"
    count = len(views)
    size = min(_PANEL_SIZE_MAX, (_IMAGE_WIDTH_MAX - _PANEL_GAP * (count - 1)) // count)
    image_size = (count * size + (count - 1) * _PANEL_GAP, size + _PANEL_TITLE_HEIGHT)
    panels = [
        _fit_panel(view, geometry.positions, i * (size + _PANEL_GAP), 0, size, perspective)
        for i, view in enumerate(views)
    ]

    # Defined by `_template_ortho_views.py`.
    _gpu_ensure()
    with tempfile.TemporaryDirectory(prefix="blmcp_object_views_") as tmpdir:
        filepath = os.path.join(tmpdir, "object_views.png")
        _render(geometry, panels, image_size, filepath)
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
    for panel in panels:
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
    return Result(
        status="ok",
        image_base64=base64.b64encode(image_data).decode("ascii"),
        image_width=image_width,
        image_height=image_height,
        projection=params.projection,
        color_type=params.color_type,
        views=view_infos,
        objects=geometry.objects,
        triangles=len(geometry.positions) // 3,
        materials=geometry.materials,
        frame=bpy.context.scene.frame_current,
        bounds_min=[round(v, 6) for v in bounds_min],
        bounds_max=[round(v, 6) for v in bounds_max],
    )
