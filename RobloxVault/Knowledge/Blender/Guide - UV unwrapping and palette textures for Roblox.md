---
title: Guide - UV unwrapping and palette textures for Roblox
type: guide
region: blender
status: docs-read
verified: 2026-12-11
sources: [https://docs.blender.org/api/current/bpy.ops.uv.html, https://docs.blender.org/api/current/bpy.types.MeshUVLoopLayer.html, https://docs.blender.org/api/current/bpy.types.UVLoopLayers.html, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/texture-specifications.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/parts/textures-decals.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/improve.md]
tags: [blender, uv, texture, palette, atlas, brain/blender]
---
# Guide - UV unwrapping and palette textures for Roblox

**Use when:** a mesh needs a texture, or a flat-colour style should use one tiny shared texture instead of many materials.

## Key facts
- Roblox UV rules: **one UV set** per mesh, all UVs inside 0 to 1, overlapping allowed.
- One material per mesh object. Several colours on one mesh therefore need a texture or vertex colours.
- Draw calls batch when meshes share `MeshId` and the same texture or SurfaceAppearance, so one palette texture reused across a whole kit is free in memory terms but only batches identical meshes.
- Roblox streaming advice: keep texel density near uniform; an atlas streams in whole at the highest resolution any user requests.
- Blender 5.3 operators (Edit Mode, faces selected):
  - `bpy.ops.mesh.mark_seam(clear=False)`
  - `bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0.001)`; methods `'ANGLE_BASED' | 'CONFORMAL' | 'MINIMUM_STRETCH'`. The operator default is now `'CONFORMAL'`; the API text itself says Angle Based usually gives better results.
  - `bpy.ops.uv.smart_project(angle_limit=1.15192, island_margin=0.0)`; angle in radians (1.15192 = 66 degrees).
  - `bpy.ops.uv.cube_project(cube_size=1.0)`
  - `bpy.ops.uv.average_islands_scale()` equalises texel density across islands.
  - `bpy.ops.uv.pack_islands(rotate=True, margin=0.001)`
- UV data in Python: `mesh.uv_layers.new(name='UVMap')`, then `layer.uv[loop_index].vector = (u, v)`. `layer.data` is deprecated in 5.3.

## How to do it
**Textured prop**
1. Finish topology, apply scale, keep the Mirror modifier if halves may share UV space.
2. Mark seams on edges the player rarely sees: undersides, back edges, inside corners, along hard edges (a hard edge already splits vertices, so a seam there costs nothing).
3. Unwrap (Angle Based). For boxy hard-surface pieces Smart UV Project at 66 degrees with island margin 0.01 is fast and good enough.
4. Average Islands Scale, then Pack Islands. Margin by texture size (starting values): 1024 map: 0.008 (8 px); 512: 0.016; 256: 0.03. Low-resolution mips bleed across smaller gaps.
5. Straighten islands that carry stripes, planks or text.
6. Texel density target (starting value): 64 px per stud for hero props, 32 for background, matching Roblox's guidance of 256 px for a 5 x 5 stud object up to 1024 for 20 x 20.

**Mirrored UVs**: unwrap one half, leave the Mirror modifier to copy it. Both halves share the same texels: half the texture area, but text and asymmetric marks are mirrored and a tangent-space normal map flips across the seam (move mirrored islands one tile over with `use_mirror_u`/`offset_u` only for baking, then move back into 0 to 1).

**Palette texture (colour atlas) for flat-colour styles**
1. Make a small image: 8 x 8 or 16 x 16 cells, each cell one flat colour, exported at 64 x 64 or 128 x 128 (cells at least 8 px wide).
2. One material, Principled BSDF, Base Color from that image.
3. For each face group: select faces, scale their UVs to zero (`S`, `0` in the UV editor) and move the point to the **centre** of the wanted cell. All corners of a face share one UV point.
4. Emissive parts stay separate objects (Neon material or an emissive mask) so glow can be controlled in Studio.
5. In Studio set the SurfaceAppearance `ResampleMode` to Pixelated, or keep cells large, so neighbouring colours do not bleed.

Unrun bpy that assigns every face of a mesh to one palette cell (API names checked):

```python
import bpy

def assign_palette_cell(obj: bpy.types.Object, face_indices, col: int, row: int, cells: int = 8) -> None:
    """Collapse the UVs of the given faces onto the centre of one palette cell."""
    mesh = obj.data
    layer = mesh.uv_layers.active or mesh.uv_layers.new(name="UVMap")
    u = (col + 0.5) / cells
    v = 1.0 - (row + 0.5) / cells          # row 0 = top row of the image
    for fi in face_indices:
        poly = mesh.polygons[fi]
        for li in poly.loop_indices:
            layer.uv[li].vector = (u, v)
```

## Pitfalls
- A second UV map (for lightmaps or baking) is not supported by Roblox; delete extras before export.
- UVs outside 0 to 1 break the documented requirement even where tiling appears to work.
- UV points on a cell border sample the neighbour at lower mip levels: always the cell centre.
- Collapsed UVs give no tangent space; do not combine a palette with a normal map.
- Every UV seam splits vertices like a hard edge does.
- A palette texture cannot be recoloured per instance by `MeshPart.Color` unless the texture is greyscale or `AlphaMode` Overlay shows the part colour through transparent cells.

## Verify in Studio
Unrun. Import a palette-textured mesh, view it from 200 studs, and look for colour bleeding between cells; test `ResampleMode` Default against Pixelated.

Related: [[Reference - SurfaceAppearance PBR maps and texture limits]], [[Guide - Vertex colours from Blender to Roblox]], [[Guide - Modular environment kits for Roblox]]
