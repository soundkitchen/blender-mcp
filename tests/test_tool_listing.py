# SPDX-FileCopyrightText: 2026 Blender Authors
#
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Checks that the MCP server exposes the expected tool listing.
"""

__all__ = ()

import asyncio
import os
import sys
import unittest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Root of the repository.
_REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Complete expected tool listing.
# When a tool is added, changed, or removed this must be updated.
# Run with `--update` to regenerate from a live server query.

# BEGIN: EXPECTED_TOOLS
EXPECTED_TOOLS = [
    {
        "name": "execute_blender_code",
        "description": "\n"
        "Execute Python code in the connected Blender instance.\n"
        "\n"
        "The code runs in Blender's Python environment with full access to ``bpy``.\n"
        "To return data, assign a JSON-serialisable dict to a variable named ``result``.\n"
        "Deferred completion via ``check_is_finished`` is only supported by the\n"
        "interactive addon server, and is rejected in background mode.\n"
        "For subdivision cage modeling, ``import blmcp_subd`` gives bmesh helpers\n"
        "(extrude, insert loops, ...) that don't depend on the 3D view,\n"
        "see ``get_modeling_guide``.\n",
        "inputSchema": {
            "properties": {
                "code": {
                    "title": "Code",
                    "type": "string"
                }
            },
            "required": [
                "code"
            ],
            "title": "execute_blender_codeArguments",
            "type": "object"
        }
    },
    {
        "name": "execute_blender_code_for_cli",
        "description": "\n"
        "Execute Python code in a background Blender process.\n"
        "\n"
        "Opens *blend_file* with ``blender --background`` and runs *code*.\n"
        "Assign a dict to ``result`` to return data.\n"
        "``import blmcp_subd`` works as with ``execute_blender_code``.\n",
        "inputSchema": {
            "properties": {
                "blend_file": {
                    "title": "Blend File",
                    "type": "string"
                },
                "code": {
                    "title": "Code",
                    "type": "string"
                }
            },
            "required": [
                "blend_file",
                "code"
            ],
            "title": "execute_blender_code_for_cliArguments",
            "type": "object"
        }
    },
    {
        "name": "get_blendfile_summary_datablocks",
        "description": "\n"
        "Return a summary of the blend file: data-block counts, active workspace, and render engine.\n",
        "inputSchema": {
            "properties": {},
            "title": "get_blendfile_summary_datablocksArguments",
            "type": "object"
        }
    },
    {
        "name": "get_blendfile_summary_datablocks_for_cli",
        "description": "\n"
        "Return a data-block summary by opening *blend_file* in background Blender.\n",
        "inputSchema": {
            "properties": {
                "blend_file": {
                    "title": "Blend File",
                    "type": "string"
                }
            },
            "required": [
                "blend_file"
            ],
            "title": "get_blendfile_summary_datablocks_for_cliArguments",
            "type": "object"
        }
    },
    {
        "name": "get_blendfile_summary_missing_files",
        "description": "\n"
        "Report external file references that are missing from disk\n"
        "(images, libraries, fonts, sounds, movie clips, caches, sequences).\n",
        "inputSchema": {
            "properties": {},
            "title": "get_blendfile_summary_missing_filesArguments",
            "type": "object"
        }
    },
    {
        "name": "get_blendfile_summary_missing_files_for_cli",
        "description": "\n"
        "Report missing file references by opening *blend_file* in background Blender.\n",
        "inputSchema": {
            "properties": {
                "blend_file": {
                    "title": "Blend File",
                    "type": "string"
                }
            },
            "required": [
                "blend_file"
            ],
            "title": "get_blendfile_summary_missing_files_for_cliArguments",
            "type": "object"
        }
    },
    {
        "name": "get_blendfile_summary_of_linked_libraries",
        "description": "\n"
        "Return a tree of directly and indirectly linked library files.\n",
        "inputSchema": {
            "properties": {},
            "title": "get_blendfile_summary_of_linked_librariesArguments",
            "type": "object"
        }
    },
    {
        "name": "get_blendfile_summary_of_linked_libraries_for_cli",
        "description": "\n"
        "Return linked-library info by opening *blend_file* in background Blender.\n",
        "inputSchema": {
            "properties": {
                "blend_file": {
                    "title": "Blend File",
                    "type": "string"
                }
            },
            "required": [
                "blend_file"
            ],
            "title": "get_blendfile_summary_of_linked_libraries_for_cliArguments",
            "type": "object"
        }
    },
    {
        "name": "get_blendfile_summary_path_info",
        "description": "\n"
        "Simple/fast access to the blend file's path, save status, age, and backups.\n",
        "inputSchema": {
            "properties": {},
            "title": "get_blendfile_summary_path_infoArguments",
            "type": "object"
        }
    },
    {
        "name": "get_blendfile_summary_path_info_for_cli",
        "description": "\n"
        "Return path info by opening *blend_file* in background Blender.\n",
        "inputSchema": {
            "properties": {
                "blend_file": {
                    "title": "Blend File",
                    "type": "string"
                }
            },
            "required": [
                "blend_file"
            ],
            "title": "get_blendfile_summary_path_info_for_cliArguments",
            "type": "object"
        }
    },
    {
        "name": "get_blendfile_summary_usage_guess",
        "description": "\n"
        "Guess the primary use-cases of the current blend file (scored 0-100 with certainty).\n",
        "inputSchema": {
            "properties": {},
            "title": "get_blendfile_summary_usage_guessArguments",
            "type": "object"
        }
    },
    {
        "name": "get_blendfile_summary_usage_guess_for_cli",
        "description": "\n"
        "Guess use-cases by opening *blend_file* in background Blender.\n",
        "inputSchema": {
            "properties": {
                "blend_file": {
                    "title": "Blend File",
                    "type": "string"
                }
            },
            "required": [
                "blend_file"
            ],
            "title": "get_blendfile_summary_usage_guess_for_cliArguments",
            "type": "object"
        }
    },
    {
        "name": "get_mesh_topology_summary",
        "description": "\n"
        "Return topology checks of the mesh object *name*, for use as a subdivision surface cage.\n"
        "\n"
        "Use while modeling with subdivision (e.g. characters) to find\n"
        "triangles, n-gons, poles, holes and symmetry problems in the cage.\n"
        "\n"
        "The cage is the mesh before modifiers (in Edit Mode, including\n"
        "unsynced edits). Vertices are listed by ``index`` with their\n"
        "object-space ``co``, edges by ``index`` and ``vertices``, faces by\n"
        "``index``, ``sides`` and ``center``. Each check holds the ``count``\n"
        "and the first 50 ``items``.\n"
        "\n"
        "``faces`` counts ``quads`` and lists ``triangles`` and ``ngons``.\n"
        "``poles`` lists vertices with 3 (``valence_3``) or 5 or more\n"
        "(``valence_5_plus``) edges on the subdivided surface (boundary\n"
        "vertices are skipped, except on joined mirror planes where their\n"
        "mirrored valence is used).\n"
        "``boundary_edges`` are open edges (holes), edges on a joined mirror\n"
        "plane are not included. ``non_manifold_edges`` have more than two\n"
        "faces, ``wire_edges`` none, ``loose_vertices`` have no edges.\n"
        "``inconsistent_normal_edges`` join faces whose normals are flipped\n"
        "relative to each other.\n"
        "``islands`` lists the parts of the cage with faces that are not\n"
        "connected to each other, the largest first, with their number of\n"
        "``vertices`` and ``faces``, smallest vertex index (``first_vertex``)\n"
        "and bounds ``center``: e.g. an arm that overlaps the body without\n"
        "being joined to it. They are parts of the cage before modifiers\n"
        "(mirrored copies are not counted), loose vertices and wire edges\n"
        "are not included.\n"
        "``creases`` counts edges and vertices with a crease, ``sharp_edges``\n"
        "the edges marked sharp.\n"
        "\n"
        "``symmetry`` checks each axis of the enabled Mirror modifiers (without\n"
        "a mirror object). Vertices within ``tolerance`` (half the merge\n"
        "distance) of the plane are on it, and ``is_joined`` is true when the\n"
        "Mirror merges and comes before subdivision, welding the cage to its\n"
        "mirrored copy along the plane. ``off_center_vertices`` are close to\n"
        "the plane but not on it, ``crossing_faces`` have vertices on both\n"
        "sides of the plane. ``vertices_on_plane``, ``vertices_positive_side``\n"
        "& ``vertices_negative_side`` count the vertices on the plane and on\n"
        "each side (they add up to all the vertices, all should be on the\n"
        "plane or on one side). ``is_separate_copy`` is true for a Mirror\n"
        "without merging of a closed mesh on one side, with no vertex on the\n"
        "plane: a separate part (e.g. one of a pair), not a half cage (open\n"
        "along its seam). It has no seam, so no off-center vertices and no\n"
        "warnings about that Mirror.\n"
        "``modifiers`` lists the modifier stack, with ``settings`` for\n"
        "Mirror, Subdivision Surface and Multiresolution.\n"
        "``subdivision_size`` compares the object-space size of the cage\n"
        "(mirrored) with the result after modifiers, as subdivision shrinks\n"
        "the shape. It is ``None`` in Edit Mode, and unless the enabled\n"
        "modifiers are joined Mirror modifiers followed by subdivision.\n"
        "``warnings`` points out problems in the stack of enabled modifiers.\n"
        "Non-finite coordinates are reported as strings (e.g. ``\"inf\"``).\n",
        "inputSchema": {
            "properties": {
                "name": {
                    "title": "Name",
                    "type": "string"
                }
            },
            "required": [
                "name"
            ],
            "title": "get_mesh_topology_summaryArguments",
            "type": "object"
        }
    },
    {
        "name": "get_modeling_guide",
        "description": "\n"
        "Return a step-by-step modeling guide for *topic*, with pitfalls, checks and tested example code.\n"
        "\n"
        "Read it before modeling, it doesn't access Blender.\n"
        "``character``: a character base mesh as a subdivision cage\n"
        "(box modeling a half body with Mirror and Subdivision Surface modifiers).\n",
        "inputSchema": {
            "properties": {
                "topic": {
                    "const": "character",
                    "title": "Topic",
                    "type": "string"
                }
            },
            "required": [
                "topic"
            ],
            "title": "get_modeling_guideArguments",
            "type": "object"
        }
    },
    {
        "name": "get_node_tree_summary",
        "description": "\n"
        "Return the nodes of a node tree with their settings, input values and links.\n"
        "\n"
        "Use to understand an existing material, world, light or node group\n"
        "before changing it, instead of reading nodes with Python.\n"
        "\n"
        "*kind* selects the data-block type and *name* its name:\n"
        "``node_group`` covers Geometry Nodes, shader node groups and\n"
        "compositor node groups.\n"
        "\n"
        "``output_node`` is the output the tree is evaluated from (for shader\n"
        "trees, the one targeting the scene's render engine, or all engines).\n"
        "Each node has its ``type``, ``used`` (feeds ``output_node`` through\n"
        "enabled inputs, or the pass-through inputs of muted nodes),\n"
        "``mute``, ``settings`` (the node's own editable properties,\n"
        "data-blocks by name) and ``inputs``. Inputs that don't apply to the\n"
        "node's current settings are omitted. Linked inputs list their\n"
        "sources in ``linked_from`` as ``\"Node.socket_identifier\"``\n"
        "(skipping Reroute nodes and muted links), others hold their ``value``.\n"
        "Frame and Reroute nodes are not listed.\n"
        "Group nodes reference their group by name in ``settings``, use\n"
        "``node_group`` to inspect it, ``groups_used`` lists the groups.\n"
        "``interface`` lists a node group's inputs and outputs.\n",
        "inputSchema": {
            "properties": {
                "kind": {
                    "enum": [
                        "material",
                        "world",
                        "light",
                        "node_group"
                    ],
                    "title": "Kind",
                    "type": "string"
                },
                "name": {
                    "title": "Name",
                    "type": "string"
                }
            },
            "required": [
                "kind",
                "name"
            ],
            "title": "get_node_tree_summaryArguments",
            "type": "object"
        }
    },
    {
        "name": "get_object_detail_summary",
        "description": "\n"
        "Return a structured summary of the object identified by *name*.\n"
        "\n"
        "Includes type, transforms, parent, children, modifiers, constraints,\n"
        "materials, visibility, data-block name, and collections.\n"
        "\n"
        "``rotation`` is always an Euler rotation in radians (in the object's\n"
        "Euler order, or ``XYZ`` when ``rotation_mode`` is not an Euler order).\n"
        "``rotation_quaternion`` (W, X, Y, Z) or ``rotation_axis_angle``\n"
        "(angle, X, Y, Z) hold the native values for those modes.\n"
        "Delta transforms are not included.\n"
        "\n"
        "``rotation`` is for reading only: when changing the rotation, write to\n"
        "the property that matches ``rotation_mode`` (``rotation_euler``,\n"
        "``rotation_quaternion`` or ``rotation_axis_angle``), writes to the\n"
        "other properties are ignored.\n",
        "inputSchema": {
            "properties": {
                "name": {
                    "title": "Name",
                    "type": "string"
                }
            },
            "required": [
                "name"
            ],
            "title": "get_object_detail_summaryArguments",
            "type": "object"
        }
    },
    {
        "name": "get_object_geometry_summary",
        "description": "\n"
        "Return world-space bounds, element counts and modifier settings of the objects in *names*.\n"
        "\n"
        "Use to check sizes, overlaps and contact between objects, and how\n"
        "modifiers shape them, before changing anything.\n"
        "\n"
        "``bounds_world`` holds the ``min``, ``max`` and ``size`` of the\n"
        "axis-aligned world-space box around the geometry after modifiers\n"
        "(as shown in the viewport) and the instances with geometry the object\n"
        "generates (e.g. with Geometry Nodes or collection instancing, measured\n"
        "by their rotated local boxes), ``None`` for objects without geometry.\n"
        "``instance_count`` is the number of those instances (instanced lights,\n"
        "cameras and empties are not counted).\n"
        "``counts_original`` (mesh objects only) and ``counts_evaluated``\n"
        "(after modifiers, instances not included) hold the number of vertices,\n"
        "edges, faces and triangles. In Edit Mode, ``counts_original`` may not\n"
        "include unsynced edits.\n"
        "``is_evaluated`` is false for objects outside the view layer (e.g. not\n"
        "linked to the scene or in an excluded collection), their\n"
        "``bounds_world``, ``counts_evaluated`` and ``instance_count`` are ``None``.\n"
        "``modifiers`` lists each modifier with its visibility flags and\n"
        "``settings`` (all editable properties, data-blocks by name).\n"
        "Geometry Nodes modifiers also list their group ``inputs`` by name.\n"
        "Names that don't match an object are listed in ``not_found``.\n",
        "inputSchema": {
            "properties": {
                "names": {
                    "items": {
                        "type": "string"
                    },
                    "title": "Names",
                    "type": "array"
                }
            },
            "required": [
                "names"
            ],
            "title": "get_object_geometry_summaryArguments",
            "type": "object"
        }
    },
    {
        "name": "get_objects_summary",
        "description": "\n"
        "Return the scene's collection hierarchy and their objects.\n"
        "\n"
        "Each collection lists its objects (name, type, parent, data name,\n"
        "selection, visibility) and nested child collections.\n",
        "inputSchema": {
            "properties": {},
            "title": "get_objects_summaryArguments",
            "type": "object"
        }
    },
    {
        "name": "get_python_api_docs",
        "description": "\n"
        "Return the Blender Python API docs for *identifier*, or list\n"
        "modules matching a trailing-``*`` discovery pattern.\n"
        "\n"
        "*identifier* should be a fully-qualified Python name (e.g.\n"
        "``bpy.app`` or ``bpy.types.Scene.frame_current``).\n"
        "The trailing-``*`` forms are supported as discovery entry-points:\n"
        "\n"
        "- ``*`` enumerates the top-level modules (``bpy``, ``bmesh``,\n"
        "  ``mathutils``, ``gpu``, ...).\n"
        "- ``X.*`` enumerates the direct-child identifiers under the\n"
        "  *X* namespace (``bpy.*`` -> ``bpy.app``, ``bpy.context``, ...).\n"
        "\n"
        "Both return a ``namespace`` response even when ``X.rst`` would\n"
        "otherwise resolve to ``exact``; the ``.*`` form lets an agent\n"
        "force the child listing.\n"
        "\n"
        "The response always carries ``kind``, ``found``, and ``identifier``.\n"
        "The remaining keys depend on ``kind``:\n"
        "\n"
        "- ``\"exact\"`` (``found=True``): ``<identifier>.rst`` was read.\n"
        "  Extra keys: ``content`` (RST text), ``examples``. When the\n"
        "  file exceeds 32 KB, ``content`` is replaced with a dot-point\n"
        "  summary of the file's top-level definitions (prefixed by a\n"
        "  header noting the truncation) and ``examples`` is empty -\n"
        "  re-query individual members for their rendered blocks.\n"
        "- ``\"namespace\"`` (``found=True``):\n"
        "  no ``<identifier>.rst`` but ``<identifier>.<child>.rst`` siblings exist.\n"
        "  Extra key: ``submodules`` (list of child identifiers).\n"
        "- ``\"definition\"`` (``found=True``):\n"
        "  *identifier* is defined inside a parent RST\n"
        "  (e.g. ``bpy.props.IntProperty`` lives in ``bpy.props.rst``).\n"
        "  Extra keys: ``content`` (rendered block), ``examples``.\n"
        "- ``\"partial\"`` (``found=False``):\n"
        "  the parent RST was located but the trailing component isn't defined in it.\n"
        "  Extra keys:\n"
        "  - ``parent`` the identifier whose RST was loaded.\n"
        "  - ``available`` top-level definitions in that RST, or for a per-class RST\n"
        "    like ``bpy.types.Scene`` the members of that class.\n"
        "  - ``submodules`` sibling identifiers ``<parent>.<child>`` with their own RSTs,\n"
        "    filtered to those whose last component contains every character of the missing tail.\n"
        "\n"
        "  For a toctree landing page like ``bpy.types`` ``available`` is empty and ``submodules``\n"
        "  is the near-miss list; for a self-contained module like ``bpy.props`` it's the reverse.\n"
        "- ``\"suggestions\"`` (``found=False``):\n"
        "  no direct match, but *identifier* appears as a component of other files.\n"
        "  Extra key: ``suggestions`` (list of full identifiers).\n"
        "- ``\"missing\"`` (``found=False``): nothing matched.\n"
        "\n"
        "``examples`` (present on the ``exact`` and ``definition`` kinds)\n"
        "is a list of ``{path, content}`` entries referenced from this documentation.\n",
        "inputSchema": {
            "properties": {
                "identifier": {
                    "title": "Identifier",
                    "type": "string"
                }
            },
            "required": [
                "identifier"
            ],
            "title": "get_python_api_docsArguments",
            "type": "object"
        }
    },
    {
        "name": "get_scene_render_summary",
        "description": "\n"
        "Return the scene's render settings, color management, world, lights and camera.\n"
        "\n"
        "Use to find out why a render looks too dark, washed out or noisy\n"
        "before changing anything.\n"
        "\n"
        "``render`` holds the engine, resolution, frame range and\n"
        "``samples`` (final render samples, ``None`` when the engine has no\n"
        "sample count). ``engine_settings`` only covers the active engine.\n"
        "``color_management`` holds the display device, view transform\n"
        "(e.g. ``AgX``), look, exposure and gamma.\n"
        "``world`` lists the Background nodes feeding the world output used by\n"
        "the render engine (color, strength and the node linked to each,\n"
        "if any, skipping Reroute nodes and muted links) and the\n"
        "Environment Texture images, it is ``None`` without a world.\n"
        "``lights`` lists every light object in the scene, including hidden ones\n"
        "(see ``hide_render`` and ``visible``). ``energy`` is in watts,\n"
        "or irradiance in W/m^2 for sun lights.\n"
        "``camera`` is the scene camera with lens, sensor, clipping, shift and\n"
        "depth of field, or ``None`` when the scene has no camera.\n"
        "``location`` and ``direction`` are in world space,\n"
        "``direction`` is ``None`` for point lights.\n",
        "inputSchema": {
            "properties": {},
            "title": "get_scene_render_summaryArguments",
            "type": "object"
        }
    },
    {
        "name": "get_screenshot_of_area_as_image",
        "description": "\n"
        "Take a screenshot of a single Blender area and return it as a PNG image.\n"
        "\n"
        "*area_ui_type* matches the area's ``ui_type``.\n"
        "\n"
        "*size_limit_in_bytes* caps the image size in bytes.\n"
        "Zero (the default) uses the MCP message size limit.\n",
        "inputSchema": {
            "properties": {
                "area_ui_type": {
                    "enum": [
                        "VIEW_3D",
                        "IMAGE_EDITOR",
                        "UV",
                        "ShaderNodeTree",
                        "CompositorNodeTree",
                        "GeometryNodeTree",
                        "TextureNodeTree",
                        "SEQUENCE_EDITOR",
                        "CLIP_EDITOR",
                        "DOPESHEET_EDITOR",
                        "GRAPH_EDITOR",
                        "NLA_EDITOR",
                        "TEXT_EDITOR",
                        "CONSOLE",
                        "INFO",
                        "TOPBAR",
                        "STATUSBAR",
                        "OUTLINER",
                        "PROPERTIES",
                        "FILE_BROWSER",
                        "SPREADSHEET",
                        "PREFERENCES"
                    ],
                    "title": "Area Ui Type",
                    "type": "string"
                },
                "size_limit_in_bytes": {
                    "default": 0,
                    "title": "Size Limit In Bytes",
                    "type": "integer"
                }
            },
            "required": [
                "area_ui_type"
            ],
            "title": "get_screenshot_of_area_as_imageArguments",
            "type": "object"
        }
    },
    {
        "name": "get_screenshot_of_window_as_image",
        "description": "\n"
        "Take a screenshot of the entire Blender window and return it as a PNG image.\n"
        "\n"
        "*size_limit_in_bytes* caps the image size in bytes.\n"
        "Zero (the default) uses the MCP message size limit.\n",
        "inputSchema": {
            "properties": {
                "size_limit_in_bytes": {
                    "default": 0,
                    "title": "Size Limit In Bytes",
                    "type": "integer"
                }
            },
            "title": "get_screenshot_of_window_as_imageArguments",
            "type": "object"
        }
    },
    {
        "name": "get_screenshot_of_window_as_json",
        "description": "\n"
        "Return a JSON description of the Blender window layout, areas, active object, and selection.\n",
        "inputSchema": {
            "properties": {},
            "title": "get_screenshot_of_window_as_jsonArguments",
            "type": "object"
        }
    },
    {
        "name": "jump_to_tab_by_name",
        "description": "\n"
        "Switch the active workspace tab to *name*.\n",
        "inputSchema": {
            "properties": {
                "name": {
                    "title": "Name",
                    "type": "string"
                }
            },
            "required": [
                "name"
            ],
            "title": "jump_to_tab_by_nameArguments",
            "type": "object"
        }
    },
    {
        "name": "jump_to_tab_by_space_type",
        "description": "\n"
        "Switch to a workspace whose main area matches *space_type*.\n"
        "\n"
        "If *allow_edits* is True and no matching workspace exists, a new one\n"
        "is created by duplicating the current workspace.\n",
        "inputSchema": {
            "properties": {
                "space_type": {
                    "title": "Space Type",
                    "type": "string"
                },
                "allow_edits": {
                    "default": False,
                    "title": "Allow Edits",
                    "type": "boolean"
                }
            },
            "required": [
                "space_type"
            ],
            "title": "jump_to_tab_by_space_typeArguments",
            "type": "object"
        }
    },
    {
        "name": "jump_to_view3d_object_by_name",
        "description": "\n"
        "Move the 3D viewport to focus on an object by *name*.\n"
        "\n"
        "If *allow_edits* is True the object may be un-hidden and its\n"
        "collections enabled to make it visible.\n",
        "inputSchema": {
            "properties": {
                "name": {
                    "title": "Name",
                    "type": "string"
                },
                "allow_edits": {
                    "default": False,
                    "title": "Allow Edits",
                    "type": "boolean"
                }
            },
            "required": [
                "name"
            ],
            "title": "jump_to_view3d_object_by_nameArguments",
            "type": "object"
        }
    },
    {
        "name": "jump_to_view3d_object_data_by_name",
        "description": "\n"
        "Move the 3D viewport to the object whose data block matches *name*.\n"
        "\n"
        "If *allow_edits* is True the object may be un-hidden and its\n"
        "collections enabled to make it visible.\n",
        "inputSchema": {
            "properties": {
                "name": {
                    "title": "Name",
                    "type": "string"
                },
                "allow_edits": {
                    "default": False,
                    "title": "Allow Edits",
                    "type": "boolean"
                }
            },
            "required": [
                "name"
            ],
            "title": "jump_to_view3d_object_data_by_nameArguments",
            "type": "object"
        }
    },
    {
        "name": "render_mesh_wireframe_as_image",
        "description": "\n"
        "Draw the mesh object *name* in orthographic views with its vertex indices, returned as a PNG image.\n"
        "\n"
        "Use while editing a mesh (e.g. a subdivision cage) to see which vertex\n"
        "index is where, then change vertices by index (``bm.verts[i]`` or\n"
        "``mesh.vertices[i]``). The indices match ``get_mesh_topology_summary``.\n"
        "\n"
        "*views* are drawn side by side at the same scale, in object space\n"
        "(``FRONT``, ``BACK``, ``RIGHT``, ``LEFT``, ``TOP``, ``BOTTOM`` as in\n"
        "Blender's numpad views), defaulting to ``FRONT`` and ``RIGHT``.\n"
        "Each view shows the result after modifiers as a gray silhouette, the\n"
        "cage (the mesh before modifiers, in Edit Mode including unsynced edits)\n"
        "with its edges, and the visible vertices with their index. Edges hidden\n"
        "behind the cage are drawn faintly, hidden vertices are not labeled.\n"
        "In Edit Mode, elements hidden by the user are not drawn.\n"
        "\n"
        "*bounds_min* & *bounds_max* (object space, pass both) limit the drawing\n"
        "to a box, zooming in on details, e.g. a character's head.\n"
        "Labels that would overlap are skipped, narrow the bounds to see them.\n"
        "For a half cage mirrored by a Mirror modifier, view it from the side\n"
        "of the cage: from the mirror plane side, the open cage shows its inside.\n"
        "\n"
        "Returns the image followed by JSON info: ``views`` (each view's screen\n"
        "axes ``right`` & ``up`` and its ``rect`` in the image: x, y from the\n"
        "bottom left, width, height), ``image_width`` & ``image_height``,\n"
        "``units_per_pixel``, the ``bounds_min``\n"
        "& ``bounds_max`` drawn, ``vertices_labeled``, ``vertices_unlabeled``\n"
        "(visible but skipped to avoid overlaps, the first 100 indices),\n"
        "``vertices_hidden`` (behind the cage in every view),\n"
        "``vertices_outside_bounds`` and, in Edit Mode,\n"
        "``vertices_hidden_in_edit_mode``. ``rect`` and ``units_per_pixel``\n"
        "match the returned image, also when it was downscaled.\n"
        "\n"
        "*size_limit_in_bytes* is the target image size in bytes.\n"
        "Zero (the default) uses the MCP message size limit.\n",
        "inputSchema": {
            "properties": {
                "name": {
                    "title": "Name",
                    "type": "string"
                },
                "views": {
                    "anyOf": [
                        {
                            "items": {
                                "enum": [
                                    "FRONT",
                                    "BACK",
                                    "RIGHT",
                                    "LEFT",
                                    "TOP",
                                    "BOTTOM"
                                ],
                                "type": "string"
                            },
                            "type": "array"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "default": None,
                    "title": "Views"
                },
                "bounds_min": {
                    "anyOf": [
                        {
                            "items": {
                                "type": "number"
                            },
                            "type": "array"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "default": None,
                    "title": "Bounds Min"
                },
                "bounds_max": {
                    "anyOf": [
                        {
                            "items": {
                                "type": "number"
                            },
                            "type": "array"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "default": None,
                    "title": "Bounds Max"
                },
                "size_limit_in_bytes": {
                    "default": 0,
                    "title": "Size Limit In Bytes",
                    "type": "integer"
                }
            },
            "required": [
                "name"
            ],
            "title": "render_mesh_wireframe_as_imageArguments",
            "type": "object"
        }
    },
    {
        "name": "render_object_views_as_image",
        "description": "\n"
        "Draw the mesh object *name* from several angles side by side, returned as a PNG image.\n"
        "\n"
        "Use to check how a model looks, e.g. after shaping it: from an angle (``THREE_QUARTER``)\n"
        "to see what the front and side views hide, with colors to check the coloring.\n"
        "Only the object and its visible mesh children are drawn (the result after modifiers),\n"
        "other objects never get in the way. The 3D view, the selection and the active object\n"
        "are not changed, so there is nothing to restore. Each call draws the current state,\n"
        "no redraw of the 3D view is needed.\n"
        "\n"
        "*views* (at most 6) are named views in object space (``FRONT``, ``BACK``, ``RIGHT``,\n"
        "``LEFT``, ``TOP``, ``BOTTOM`` as in Blender's numpad views, ``THREE_QUARTER``: front\n"
        "right, a little above) or directions from the object towards the viewer, e.g.\n"
        "``[0, -1, 0.3]`` for the front, a little above. Defaults to ``FRONT``, ``RIGHT`` and\n"
        "``THREE_QUARTER``. Each view is framed to fit the drawn geometry, the up axis is as\n"
        "close to +Z as possible.\n"
        "\n"
        "*projection* is ``PERSPECTIVE`` (the default, a 50 mm lens) or ``ORTHOGRAPHIC``.\n"
        "*color_type* (as in Solid shading) is ``SINGLE`` (gray), ``MATERIAL`` (the default:\n"
        "the base color of the material's shader when it's a value, otherwise the viewport\n"
        "display color) or ``ATTRIBUTE`` (the active color attribute), gray where there is none.\n"
        "Lighting is simple, textures and shader nodes are not shown: check the final look\n"
        "with a render or a screenshot.\n"
        "\n"
        "*bounds_min* & *bounds_max* (object space, pass both) limit the drawing to a box,\n"
        "zooming in on details, e.g. a character's head: triangles with their center\n"
        "outside are not drawn.\n"
        "\n"
        "*frames* (at most 12, and at most 24 panels with the views) draws the object at\n"
        "each scene frame, one row per frame from the top, e.g. to check a pose or an\n"
        "animation. Every frame is seen from the same place, in object space: deformations\n"
        "(an armature, shape keys) show, the object's own movement (its location, rotation)\n"
        "doesn't. The scene's current frame is restored afterwards, with the animated values\n"
        "changed without a keyframe (e.g. a bone posed but not keyed). Frame change handlers\n"
        "run for each frame.\n"
        "\n"
        "Returns the image followed by JSON info: ``views`` (each view's ``direction``\n"
        "towards the viewer, screen axes ``right`` & ``up``, ``rect`` in the image: x, y from\n"
        "the bottom left, width, height, ``units_per_pixel`` when orthographic, the viewer's\n"
        "position ``eye`` when perspective), ``image_width`` & ``image_height``,\n"
        "``objects`` drawn, ``triangles`` drawn, ``materials`` (with ``MATERIAL``: name,\n"
        "linear ``color`` and its ``source``, ``BASE_COLOR`` or ``VIEWPORT``), the scene's\n"
        "current ``frame``, and the ``bounds_min`` & ``bounds_max`` drawn. With *frames*,\n"
        "``frames`` lists each ``frame`` with its row's ``y`` and ``triangles`` (instead of\n"
        "``triangles``), the ``rect`` of the views are in the first row.\n"
        "``rect``, ``y`` and ``units_per_pixel`` match the returned image, also when it was\n"
        "downscaled.\n"
        "\n"
        "*size_limit_in_bytes* is the target image size in bytes.\n"
        "Zero (the default) uses the MCP message size limit.\n",
        "inputSchema": {
            "properties": {
                "name": {
                    "title": "Name",
                    "type": "string"
                },
                "views": {
                    "anyOf": [
                        {
                            "items": {
                                "anyOf": [
                                    {
                                        "enum": [
                                            "FRONT",
                                            "BACK",
                                            "RIGHT",
                                            "LEFT",
                                            "TOP",
                                            "BOTTOM",
                                            "THREE_QUARTER"
                                        ],
                                        "type": "string"
                                    },
                                    {
                                        "items": {
                                            "type": "number"
                                        },
                                        "type": "array"
                                    }
                                ]
                            },
                            "type": "array"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "default": None,
                    "title": "Views"
                },
                "projection": {
                    "default": "PERSPECTIVE",
                    "enum": [
                        "PERSPECTIVE",
                        "ORTHOGRAPHIC"
                    ],
                    "title": "Projection",
                    "type": "string"
                },
                "color_type": {
                    "default": "MATERIAL",
                    "enum": [
                        "SINGLE",
                        "MATERIAL",
                        "ATTRIBUTE"
                    ],
                    "title": "Color Type",
                    "type": "string"
                },
                "bounds_min": {
                    "anyOf": [
                        {
                            "items": {
                                "type": "number"
                            },
                            "type": "array"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "default": None,
                    "title": "Bounds Min"
                },
                "bounds_max": {
                    "anyOf": [
                        {
                            "items": {
                                "type": "number"
                            },
                            "type": "array"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "default": None,
                    "title": "Bounds Max"
                },
                "frames": {
                    "anyOf": [
                        {
                            "items": {
                                "type": "integer"
                            },
                            "type": "array"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "default": None,
                    "title": "Frames"
                },
                "size_limit_in_bytes": {
                    "default": 0,
                    "title": "Size Limit In Bytes",
                    "type": "integer"
                }
            },
            "required": [
                "name"
            ],
            "type": "object",
            "title": "render_object_views_as_imageArguments"
        }
    },
    {
        "name": "render_reference_comparison_as_image",
        "description": "\n"
        "Compare the mesh object *name* with a reference image of the subject, returned as a JPEG image.\n"
        "\n"
        "Use to check a model's shape against a photo or drawing: the widths along each part,\n"
        "how parts join the body, the shape of the head. The model is drawn after modifiers,\n"
        "with its visible mesh children (e.g. eyes), in an orthographic *view* in object space\n"
        "(``FRONT``, ``BACK``, ``RIGHT``, ``LEFT``, ``TOP``, ``BOTTOM`` as in Blender's numpad\n"
        "views), scaled and placed onto the subject in the reference.\n"
        "\n"
        "The image has two panels at the same scale and region: the reference with the model's\n"
        "outline (yellow) on it, and the shaded model. Pick the reference taken most straight\n"
        "on from the view's side: references are usually in perspective, which shifts the\n"
        "outline slightly, mostly in the parts closest to and furthest from the camera.\n"
        "\n"
        "*image_path* is the absolute path of the reference (PNG, JPEG...), read from disk.\n"
        "*subject_box* is the subject's box in it, ``[left, top, right, bottom]`` in pixels\n"
        "from the top left of the image. It may be left out for a reference with a transparent\n"
        "background (at least 5% of the subject's box transparent): the box is then taken from\n"
        "the opaque pixels.\n"
        "\n"
        "*fit* picks the size matched between the model and the subject: ``HEIGHT`` (default)\n"
        "or ``WIDTH``, e.g. for a subject lying down. Their centers are aligned.\n"
        "\n"
        "*bounds_min* & *bounds_max* (object space, pass both) limit the model to a box, to\n"
        "compare a part (e.g. the head) with a *subject_box* around the same part.\n"
        "\n"
        "With a transparent background, the subject's opaque pixels (inside *subject_box*) are\n"
        "compared with the model: the reference panel colors the parts only in the model (red) and only in the\n"
        "reference (blue), the model panel shows the reference's outline (cyan).\n"
        "\n"
        "Returns the image followed by JSON info: ``panels`` (``rect`` in the image: x, y from\n"
        "the bottom left, width, height), ``right`` & ``up`` (the screen axes),\n"
        "``units_per_pixel``, ``objects`` drawn, ``subject_box`` used,\n"
        "``units_per_reference_pixel``, ``model_size`` & ``subject_size`` (width and height\n"
        "on the screen axes, in object units) and ``size_ratio`` (model / subject, the\n"
        "fitted one is 1). With a transparent background also: ``overlap`` (intersection over\n"
        "union), ``model_only`` & ``reference_only`` (fractions of the subject's area), and\n"
        "``differences``: the red and blue areas split into parts where they narrow, the largest\n"
        "first, each with its ``kind`` (``model_only``: the model sticks out there, too wide or\n"
        "too long; ``reference_only``: the model is missing it, too narrow or too short), its\n"
        "``area`` (fraction of the subject's area), its range on the two screen axes in object\n"
        "coordinates (e.g. ``y`` & ``z``) and its ``thickness`` (object units, across its\n"
        "thickest part). A part thinner than ``thin_limit`` but long is marked ``thin``: a thin\n"
        "part of the subject (a leg, a tail, an ear's tip) missing or moved, or a strip along\n"
        "the outline (e.g. from perspective). ``differences_omitted`` gives the ``count`` of the\n"
        "parts left out of the list and their area per kind, and ``minor_differences`` sums up\n"
        "per kind the parts too short or too small to list, with the ``thin_limit`` (object\n"
        "units).\n"
        "\n"
        "*size_limit_in_bytes* is the target image size in bytes, the image is downscaled to fit\n"
        "(an error when it can't). Zero (the default) uses the MCP message size limit.\n",
        "inputSchema": {
            "properties": {
                "name": {
                    "title": "Name",
                    "type": "string"
                },
                "image_path": {
                    "title": "Image Path",
                    "type": "string"
                },
                "view": {
                    "enum": [
                        "FRONT",
                        "BACK",
                        "RIGHT",
                        "LEFT",
                        "TOP",
                        "BOTTOM"
                    ],
                    "title": "View",
                    "type": "string"
                },
                "subject_box": {
                    "anyOf": [
                        {
                            "items": {
                                "type": "number"
                            },
                            "type": "array"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "default": None,
                    "title": "Subject Box"
                },
                "fit": {
                    "default": "HEIGHT",
                    "enum": [
                        "HEIGHT",
                        "WIDTH"
                    ],
                    "title": "Fit",
                    "type": "string"
                },
                "bounds_min": {
                    "anyOf": [
                        {
                            "items": {
                                "type": "number"
                            },
                            "type": "array"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "default": None,
                    "title": "Bounds Min"
                },
                "bounds_max": {
                    "anyOf": [
                        {
                            "items": {
                                "type": "number"
                            },
                            "type": "array"
                        },
                        {
                            "type": "null"
                        }
                    ],
                    "default": None,
                    "title": "Bounds Max"
                },
                "size_limit_in_bytes": {
                    "default": 0,
                    "title": "Size Limit In Bytes",
                    "type": "integer"
                }
            },
            "required": [
                "name",
                "image_path",
                "view"
            ],
            "type": "object",
            "title": "render_reference_comparison_as_imageArguments"
        }
    },
    {
        "name": "render_thumbnail_as_image",
        "description": "\n"
        "Render a small, low-quality thumbnail and return it as a PNG image (temporarily overrides settings).\n"
        "\n"
        "Fast enough to check the result of each change visually.\n"
        "Returns the image followed by JSON render info: ``filepath``,\n"
        "``image_width`` & ``image_height`` (of the returned image),\n"
        "``render_width`` & ``render_height``, ``engine``,\n"
        "``render_time_seconds`` (approximate), and ``restore_failed``\n"
        "when some temporarily overridden settings could not be restored.\n"
        "Fails when another render is running.\n"
        "\n"
        "*size_limit_in_bytes* is the target image size in bytes.\n"
        "Zero (the default) uses the MCP message size limit.\n"
        "When even the smallest downscaled image exceeds it, that image is returned anyway.\n",
        "inputSchema": {
            "properties": {
                "size_limit_in_bytes": {
                    "default": 0,
                    "title": "Size Limit In Bytes",
                    "type": "integer"
                }
            },
            "title": "render_thumbnail_as_imageArguments",
            "type": "object"
        }
    },
    {
        "name": "render_thumbnail_to_path",
        "description": "\n"
        "Render a small, low-quality thumbnail to *output_path* (temporarily overrides settings).\n",
        "inputSchema": {
            "properties": {
                "output_path": {
                    "title": "Output Path",
                    "type": "string"
                }
            },
            "required": [
                "output_path"
            ],
            "title": "render_thumbnail_to_pathArguments",
            "type": "object"
        }
    },
    {
        "name": "render_viewport_as_image",
        "description": "\n"
        "Render the current scene using current render settings and return it as a PNG image.\n"
        "\n"
        "Use to check the final look (materials, lighting, composition),\n"
        "this can be slow depending on the render settings.\n"
        "The image is downscaled when needed: to 2048 pixels at most\n"
        "(longest dimension), then to fit *size_limit_in_bytes*.\n"
        "Returns the image followed by JSON render info: ``filepath``\n"
        "(the full resolution render), ``image_width`` & ``image_height``\n"
        "(of the returned image), ``render_width`` & ``render_height``,\n"
        "``engine``, ``render_time_seconds`` (approximate), and ``restore_failed``\n"
        "when some temporarily overridden settings could not be restored.\n"
        "Fails when another render is running.\n"
        "\n"
        "*size_limit_in_bytes* is the target image size in bytes.\n"
        "Zero (the default) uses the MCP message size limit.\n"
        "When even the smallest downscaled image exceeds it, that image is returned anyway.\n",
        "inputSchema": {
            "properties": {
                "size_limit_in_bytes": {
                    "default": 0,
                    "title": "Size Limit In Bytes",
                    "type": "integer"
                }
            },
            "title": "render_viewport_as_imageArguments",
            "type": "object"
        }
    },
    {
        "name": "render_viewport_to_path",
        "description": "\n"
        "Render the current scene to *output_path* using current render settings.\n",
        "inputSchema": {
            "properties": {
                "output_path": {
                    "title": "Output Path",
                    "type": "string"
                }
            },
            "required": [
                "output_path"
            ],
            "title": "render_viewport_to_pathArguments",
            "type": "object"
        }
    },
    {
        "name": "search_api_docs",
        "description": "\n"
        "Full-text search over the bundled Blender Python API reference.\n"
        "\n"
        "Returns a ranked list of hits. Each hit has:\n"
        "\n"
        "- ``path``: file path relative to the bundled docs.\n"
        "- ``text``: the matching paragraph plus ``context``\n"
        "  paragraphs on either side.\n"
        "- ``breadcrumb``: the section path containing the hit\n"
        "  (``Section > Sub-section > ...``).\n"
        "- ``index``: the hit's position in the result list.\n"
        "- ``score``: a relevance score; higher is better.\n"
        "\n"
        "The query is tokenised on whitespace and matched\n"
        "case-insensitively. Every token must appear somewhere in\n"
        "the paragraph body, the file path, or an enclosing section\n"
        "title - in any order. Common English stop-words (``the``,\n"
        "``a``, ``how``, ``to``, ...) are dropped, so natural\n"
        "phrasings like ``\"how to bake\"`` work as expected. Regular\n"
        "expressions are not supported.\n"
        "\n"
        "Use ``context`` to pull more surrounding paragraphs into\n"
        "each hit (symmetric, default 0). Use ``index`` with the\n"
        "position of a previous hit (same query) to get that hit\n"
        "alone with its text widened to its enclosing section.\n"
        "\n"
        "Read-only; consults bundled RST files only.\n",
        "inputSchema": {
            "properties": {
                "query": {
                    "title": "Query",
                    "type": "string"
                },
                "max_results": {
                    "default": 20,
                    "title": "Max Results",
                    "type": "integer"
                },
                "context": {
                    "default": 0,
                    "title": "Context",
                    "type": "integer"
                },
                "index": {
                    "anyOf": [
                        {"type": "integer"},
                        {"type": "null"}
                    ],
                    "default": None,
                    "title": "Index"
                }
            },
            "required": [
                "query"
            ],
            "title": "search_api_docsArguments",
            "type": "object"
        }
    },
    {
        "name": "search_manual_docs",
        "description": "\n"
        "Full-text search over the bundled Blender user manual.\n"
        "\n"
        "Returns a ranked list of hits. Each hit has:\n"
        "\n"
        "- ``path``: file path relative to the bundled docs.\n"
        "- ``text``: the matching paragraph plus ``context``\n"
        "  paragraphs on either side.\n"
        "- ``breadcrumb``: the section path containing the hit\n"
        "  (``Section > Sub-section > ...``).\n"
        "- ``index``: the hit's position in the result list.\n"
        "- ``score``: a relevance score; higher is better.\n"
        "\n"
        "The query is tokenised on whitespace and matched\n"
        "case-insensitively. Every token must appear somewhere in\n"
        "the paragraph body, the file path, or an enclosing section\n"
        "title - in any order. Common English stop-words (``the``,\n"
        "``a``, ``how``, ``to``, ...) are dropped, so natural\n"
        "phrasings like ``\"how to bake\"`` work as expected. Regular\n"
        "expressions are not supported.\n"
        "\n"
        "Use ``context`` to pull more surrounding paragraphs into\n"
        "each hit (symmetric, default 0). Use ``index`` with the\n"
        "position of a previous hit (same query) to get that hit\n"
        "alone with its text widened to its enclosing section.\n"
        "\n"
        "Read-only; consults bundled RST files only.\n",
        "inputSchema": {
            "properties": {
                "query": {
                    "title": "Query",
                    "type": "string"
                },
                "max_results": {
                    "default": 20,
                    "title": "Max Results",
                    "type": "integer"
                },
                "context": {
                    "default": 0,
                    "title": "Context",
                    "type": "integer"
                },
                "index": {
                    "anyOf": [
                        {"type": "integer"},
                        {"type": "null"}
                    ],
                    "default": None,
                    "title": "Index"
                }
            },
            "required": [
                "query"
            ],
            "title": "search_manual_docsArguments",
            "type": "object"
        }
    }
]
# END: EXPECTED_TOOLS


def _list_tools() -> list[dict[str, object]]:
    """
    Starts the MCP server and returns the full tool listing.
    """

    # Async is required because the MCP client SDK is async-only.
    async def _run() -> list[dict[str, object]]:
        env = os.environ.copy()
        env["PYTHONPATH"] = os.path.join(_REPO_DIR, "mcp")
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "blmcp"],
            env=env,
        )
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                result = await session.list_tools()
                return [
                    {
                        "name": t.name,
                        "description": t.description,
                        "inputSchema": t.input_schema,
                    }
                    for t in result.tools
                ]

    return asyncio.run(_run())


class TestToolListing(unittest.TestCase):
    """
    Checks that the live tool listing matches the frozen snapshot.
    """

    _tools: list[dict[str, object]]

    @classmethod
    def setUpClass(cls) -> None:
        cls._tools = _list_tools()

    def test_tools_match_expected(self) -> None:
        """
        Checks that the live tool listing exactly matches ``EXPECTED_TOOLS``.
        """
        self.assertEqual(self._tools, EXPECTED_TOOLS)


def _update_expected_tools() -> None:
    """
    Re-generates the ``EXPECTED_TOOLS`` block from a live server query.
    """
    import json
    import subprocess

    filepath = os.path.abspath(__file__)
    with open(filepath, "r", encoding="utf-8") as fh:
        source = fh.read()
    begin = source.index("# BEGIN: EXPECTED_TOOLS\n") + len("# BEGIN: EXPECTED_TOOLS\n")
    end = source.index("# END: EXPECTED_TOOLS\n")
    formatted = json.dumps(_list_tools(), indent=4)
    formatted = (
        formatted.replace(": true", ": True")
        .replace(": false", ": False")
        .replace(": null", ": None")
    )
    formatted = formatted.replace("\\n", '\\n"\n"')
    # Also handles the `\n"` case (no trailing empty string).
    formatted = formatted.replace('\\n"\n""', '\\n"')
    formatted = "EXPECTED_TOOLS = " + formatted + "\n"
    with open(filepath, "w", encoding="utf-8") as fh:
        fh.write(source[:begin] + formatted + source[end:])
    subprocess.check_call(["autopep8", "--in-place", filepath])


if __name__ == "__main__":
    if "--update" in sys.argv:
        sys.argv.remove("--update")
        _update_expected_tools()
    else:
        unittest.main()
