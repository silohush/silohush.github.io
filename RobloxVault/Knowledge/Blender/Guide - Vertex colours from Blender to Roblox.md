---
title: Guide - Vertex colours from Blender to Roblox
type: guide
region: blender
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/blender.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/importer.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/EditableMesh.yaml, https://docs.blender.org/api/current/bpy.types.AttributeGroupMesh.html, https://docs.blender.org/api/current/bpy.types.ByteColorAttributeValue.html, https://docs.blender.org/api/current/bpy.ops.geometry.html, https://docs.blender.org/api/current/bpy.ops.paint.html, https://docs.blender.org/api/current/bpy.ops.object.html, https://docs.blender.org/api/current/bpy.ops.export_scene.html, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [blender, vertex-colour, attributes, import, bake, brain/blender]
---
# Guide - Vertex colours from Blender to Roblox

**Use when:** colouring a low-poly mesh without a texture, or adding baked shading to one.

## Key facts
Blender (5.3 API):
- Colours live in **color attributes**: `mesh.color_attributes.new(name, type, domain)`. Types `'BYTE_COLOR'` (8-bit) and `'FLOAT_COLOR'`; domains `'POINT'` (per vertex, blends across faces) and `'CORNER'` (per face corner, allows hard colour borders).
- Each value has `.color` (scene linear RGBA) and `.color_srgb` (sRGB RGBA). Write hex or picker colours to `.color_srgb`.
- Active attribute for painting and export: `mesh.color_attributes.active_color = attr`; render fallback: `render_color_index`. `mesh.vertex_colors` is the deprecated legacy API.
- Operators: `bpy.ops.geometry.color_attribute_add(name='Color', domain='CORNER', data_type='BYTE_COLOR', color=(1,1,1,1))`; in Vertex Paint mode `bpy.ops.paint.vertex_color_set()` fills the selection with the brush colour (Ctrl+X in the UI, per the Roblox Blender page); `bpy.ops.paint.vertex_color_dirt(blur_strength=1.0, blur_iterations=1, dirt_only=False)` is a fast fake AO.
- True AO bake to colours: Cycles, `bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')` writes into the active color attribute.
- Export: FBX `colors_type='SRGB'` (default; `'LINEAR'`, `'NONE'`) and `prioritize_active_color=True` to write the active attribute first, because other software may keep only the first. glTF `export_vertex_color='ACTIVE'`.

Roblox (what the docs say, and what they do not):
- The Importer page lists vertex colours among the features `.fbx` and `.gltf` support. Per-object option **Ignore Vertex Colors**, default off, so colours are kept unless you tick it.
- Roblox's Blender page recommends vertex paint for cheap colour variation, used together with default materials, `MaterialVariant` and `SurfaceAppearance`, and says it can reduce texture memory and draw calls.
- **Not documented** on the pages read: how vertex colour combines with `BasePart.Color`, `TextureID` and SurfaceAppearance (multiply is the usual behaviour: recall, unchecked), whether alpha is used, which colour space the importer expects, and what happens with more than one colour attribute.
- No MeshPart property exposes imported vertex colours at runtime. The Marketplace requirement pages mention `MeshPart.VertexColor` "default 1, 1, 1", but neither the MeshPart class page nor the 0.750 API dump has that member (only `DataModelMesh.VertexColor`, a Vector3 tint on SpecialMesh-style meshes). Treat imported vertex colours as baked in.
- `EditableMesh` can read and write per-corner colours (`GetColors`, `GetColor`, `SetColor`, `SetColorAlpha`, `SetFaceColors`), which is the only scripted route.

## How to do it
1. Add one attribute named `Color`, domain Face Corner, type Byte Color. Delete any others.
2. Flat-colour styles: select faces in Edit Mode, switch to Vertex Paint, set the colour, fill. One attribute replaces several materials, so the object keeps a single material and imports as one MeshPart.
3. Optional shading: bake AO into a second attribute, multiply it into `Color` (keep AO subtle: remap to 0.6..1.0), then delete the AO attribute.
4. In Studio set the MeshPart `Color` to white and the material to SmoothPlastic so the vertex colours read unmodified (assumption until tested).

Unrun bpy (API names checked):

```python
import bpy

def paint_faces(obj: bpy.types.Object, face_rgb: dict[int, tuple[float, float, float]]) -> None:
    """face_rgb maps polygon index -> sRGB colour (0..1). Unlisted faces become white."""
    mesh = obj.data
    attr = mesh.color_attributes.get("Color")
    if attr is None:
        attr = mesh.color_attributes.new("Color", 'BYTE_COLOR', 'CORNER')
    mesh.color_attributes.active_color = attr
    for poly in mesh.polygons:
        r, g, b = face_rgb.get(poly.index, (1.0, 1.0, 1.0))
        for li in poly.loop_indices:
            attr.data[li].color_srgb = (r, g, b, 1.0)
```

## Pitfalls
- Point-domain colours blend across each triangle; flat styles need the corner domain.
- Hard colour borders split vertices, like hard normals.
- Blender's solid view shows attributes only with Viewport Shading > Color > Attribute; a material shows them only through a Color Attribute node. Neither affects export.
- If the model arrives too dark or washed out, the colour space is the suspect: re-export FBX with `colors_type='LINEAR'` and compare.
- Vertex colours cannot be changed per instance at runtime; team colours need separate meshes, a tint mask or `MeshPart.Color` over a white mesh.

## Verify in Studio
Unrun, and the import behaviour is the main unknown. Test a cube with six corner-domain face colours as FBX and GLB: do colours appear, do they multiply with `MeshPart.Color`, do they survive a SurfaceAppearance, and do hex values match?

Related: [[Guide - UV unwrapping and palette textures for Roblox]], [[Reference - Studio 3D Importer settings]], Reference - EditableMesh and EditableImage (planned)
