# SPDX-FileCopyrightText: 2026 Blender Authors
#
# SPDX-License-Identifier: GPL-3.0-or-later

# pylint: disable=C0114  # See tool doc-string.

__all__ = (
    "register",
)

from mcp.server.mcpserver import Image, MCPServer  # pylint: disable=import-error,no-name-in-module
from mcp.types import ToolAnnotations  # pylint: disable=import-error,no-name-in-module

from blmcp.tools.render_object_views_as_image_toolcode import (
    ColorTypeName,
    Params,
    ProjectionName,
    ViewName,
)
from blmcp.tools_helpers import (
    toolcode_format_call,
    toolcode_load_from_filepath,
    toolcode_wrap_with_calling_convention,
)
from blmcp.tools_helpers.connection import send_code
from blmcp.tools_helpers.render_image import render_response_as_image_and_info

_TOOL_CALL = toolcode_wrap_with_calling_convention(toolcode_load_from_filepath(__file__))


def register(mcp: MCPServer) -> None:
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Render Object Views as Image",
            read_only_hint=True,
        ),
        # The result is unstructured (image + JSON text), see `render_viewport_as_image`.
        structured_output=False,
    )
    def render_object_views_as_image(
        name: str,
        views: list[ViewName | list[float]] | None = None,
        projection: ProjectionName = "PERSPECTIVE",
        color_type: ColorTypeName = "MATERIAL",
        bounds_min: list[float] | None = None,
        bounds_max: list[float] | None = None,
        frames: list[int] | None = None,
        size_limit_in_bytes: int = 0,
    ) -> tuple[Image, str]:
        """
        Draw the mesh object *name* from several angles side by side, returned as a PNG image.

        Use to check how a model looks, e.g. after shaping it: from an angle (``THREE_QUARTER``)
        to see what the front and side views hide, with colors to check the coloring.
        Only the object and its visible mesh children are drawn (the result after modifiers),
        other objects never get in the way. The 3D view, the selection and the active object
        are not changed, so there is nothing to restore. Each call draws the current state,
        no redraw of the 3D view is needed.

        *views* (at most 6) are named views in object space (``FRONT``, ``BACK``, ``RIGHT``,
        ``LEFT``, ``TOP``, ``BOTTOM`` as in Blender's numpad views, ``THREE_QUARTER``: front
        right, a little above) or directions from the object towards the viewer, e.g.
        ``[0, -1, 0.3]`` for the front, a little above. Defaults to ``FRONT``, ``RIGHT`` and
        ``THREE_QUARTER``. Each view is framed to fit the drawn geometry, the up axis is as
        close to +Z as possible.

        *projection* is ``PERSPECTIVE`` (the default, a 50 mm lens) or ``ORTHOGRAPHIC``.
        *color_type* (as in Solid shading) is ``SINGLE`` (gray), ``MATERIAL`` (the default:
        the base color of the material's shader when it's a value, otherwise the viewport
        display color) or ``ATTRIBUTE`` (the active color attribute), gray where there is none.
        Lighting is simple, textures and shader nodes are not shown: check the final look
        with a render or a screenshot.

        *bounds_min* & *bounds_max* (object space, pass both) limit the drawing to a box,
        zooming in on details, e.g. a character's head: triangles with their center
        outside are not drawn.

        *frames* (at most 12, and at most 24 panels with the views) draws the object at
        each scene frame, one row per frame from the top, e.g. to check a pose or an
        animation. Every frame is seen from the same place, in object space: deformations
        (an armature, shape keys) show, the object's own movement (its location, rotation)
        doesn't. The scene's current frame is restored afterwards, with the animated values
        changed without a keyframe (e.g. a bone posed but not keyed). Frame change handlers
        run for each frame.

        Returns the image followed by JSON info: ``views`` (each view's ``direction``
        towards the viewer, screen axes ``right`` & ``up``, ``rect`` in the image: x, y from
        the bottom left, width, height, ``units_per_pixel`` when orthographic, the viewer's
        position ``eye`` when perspective), ``image_width`` & ``image_height``,
        ``objects`` drawn, ``triangles`` drawn, ``materials`` (with ``MATERIAL``: name,
        linear ``color`` and its ``source``, ``BASE_COLOR`` or ``VIEWPORT``), the scene's
        current ``frame``, and the ``bounds_min`` & ``bounds_max`` drawn. With *frames*,
        ``frames`` lists each ``frame`` with its row's ``y`` and ``triangles`` (instead of
        ``triangles``), the ``rect`` of the views are in the first row.
        ``rect``, ``y`` and ``units_per_pixel`` match the returned image, also when it was
        downscaled.

        *size_limit_in_bytes* is the target image size in bytes.
        Zero (the default) uses the MCP message size limit.
        """
        p = Params(
            name=name,
            views=list(views) if views else ["FRONT", "RIGHT", "THREE_QUARTER"],
            projection=projection,
            color_type=color_type,
            bounds_min=bounds_min,
            bounds_max=bounds_max,
            frames=frames,
            size_limit_in_bytes=size_limit_in_bytes,
        )
        response = send_code(toolcode_format_call(_TOOL_CALL, p), strict_json=True)
        return render_response_as_image_and_info(response)
