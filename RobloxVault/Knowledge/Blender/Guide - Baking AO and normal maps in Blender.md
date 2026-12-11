---
title: Guide - Baking AO and normal maps in Blender
type: guide
region: blender
status: docs-read
verified: 2026-12-11
sources: [https://docs.blender.org/manual/en/latest/render/cycles/baking.html, https://docs.blender.org/api/current/bpy.ops.object.html, https://docs.blender.org/api/current/bpy.types.BakeSettings.html, https://docs.blender.org/api/current/bpy.types.BlendDataImages.html, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SurfaceAppearance.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/texture-specifications.md]
tags: [blender, baking, normal-map, ao, cycles, brain/blender]
---
# Guide - Baking AO and normal maps in Blender

**Use when:** transferring detail from a high-poly model to a low-poly game mesh, or baking shading into a colour map or vertex colours.

## Key facts
- Baking is a Cycles feature: set the render engine to Cycles first (`scene.render.engine = 'CYCLES'`; identifier from memory, the API page lists only the default EEVEE item).
- The bake writes into the **active, selected Image Texture node** of each material on the target object. No such node means nothing is baked for that material. With `target='VERTEX_COLORS'` it writes to the active color attribute instead.
- Operator (5.3 API): `bpy.ops.object.bake(type='COMBINED', pass_filter=set(), width=512, height=512, margin=16, margin_type='EXTEND', use_selected_to_active=False, max_ray_distance=0.0, cage_extrusion=0.0, cage_object='', normal_space='TANGENT', normal_r='POS_X', normal_g='POS_Y', normal_b='POS_Z', target='IMAGE_TEXTURES', save_mode='INTERNAL', use_clear=False, use_cage=False, ...)`.
- Bake types: COMBINED, AO, SHADOW, POSITION, NORMAL, UV, ROUGHNESS, EMIT, ENVIRONMENT, DIFFUSE, GLOSSY, TRANSMISSION. Margin types: EXTEND, ADJACENT_FACES. Normal space: TANGENT, OBJECT.
- Roblox needs **tangent space, OpenGL** normal maps: Blender's default swizzle R +X, G +Y, B +Z is already that. Roughness, metalness and emissive maps are single-channel greyscale; all maps the same size as the colour map.
- Roblox has no ambient occlusion map slot in `SurfaceAppearance`. Multiply AO into the colour map or into vertex colours.

## How to do it
**Normal map, high to low**
1. Low-poly: final topology, triangulated (or add a Triangulate modifier so bake and export use the same diagonals), UVs unwrapped with no overlaps for the bake, smooth shaded with sharp edges where there are UV seams.
2. High-poly sits in the same place. Name pairs `Thing_low`, `Thing_high`.
3. Low-poly material: add an Image Texture node with a new image (1024 x 1024, Non-Color), select it.
4. Select high, then shift-select low (low active). Bake type Normal, Selected to Active on, Cage on with Extrusion 0.02 to 0.1 studs (starting value: just enough for the cage to cover the high-poly), Margin 16 px at 1024 (8 at 512).
5. Bake, save the image as PNG, wire it through a Normal Map node into the Principled BSDF Normal input.

**AO into the colour map**: bake type AO, 64 or more samples, to an image; multiply over the albedo at 40 to 70 percent in an image editor. For texture-free styles bake with `target='VERTEX_COLORS'`.

**Combined / Diffuse (procedural materials to a texture)**: bake type DIFFUSE with only the Color contribution (`pass_filter={'COLOR'}`), so no lighting is baked into the albedo. Use COMBINED only for a deliberately pre-lit look; baked lighting fights Roblox's dynamic lighting.

Unrun bpy (operator arguments checked against the 5.3 API; `scene.cycles.samples` belongs to the Cycles add-on and is not in the pages read):

```python
import bpy

def bake_normal(low: bpy.types.Object, high: bpy.types.Object, size: int = 1024, extrusion: float = 0.05) -> bpy.types.Image:
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    image = bpy.data.images.new(f"{low.name}_normal", size, size, alpha=False, is_data=True)

    mat = low.active_material
    nodes = mat.node_tree.nodes
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = image
    nodes.active = tex                      # the bake target is the active image node

    bpy.ops.object.select_all(action='DESELECT')
    high.select_set(True)
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    bpy.ops.object.bake(
        type='NORMAL', normal_space='TANGENT',
        normal_r='POS_X', normal_g='POS_Y', normal_b='POS_Z',
        use_selected_to_active=True, use_cage=True, cage_extrusion=extrusion,
        margin=16, margin_type='EXTEND', use_clear=True,
    )
    image.filepath_raw = f"//{low.name}_normal.png"
    image.file_format = 'PNG'
    image.save()
    return image
```

## Pitfalls and common artefacts
- **Skewed detail near edges**: no cage, so rays follow averaged normals. Use a cage, or add support loops.
- **Missing patches or holes**: extrusion or max ray distance too small; the cage does not enclose the high-poly.
- **Stray projections** (a finger baked onto the palm): rays hit the wrong part. Explode the pieces apart for the bake, or bake in groups.
- **Seam lines**: margin too small, or a hard edge without a UV seam. Rule: every hard edge is a UV seam (not the reverse).
- **Black bake**: flipped normals on the high-poly, the image node not selected, or a hidden-in-render object.
- **Dents instead of bumps in Roblox**: green channel flipped somewhere on the way; Roblox expects G up.
- **Mirrored or overlapping UVs** double-bake: move mirrored islands one UV tile to the side for the bake, then back into 0 to 1.
- **Triangulation mismatch**: baked with quads, exported with different diagonals: shading swims. Triangulate before baking.
- Flat-shaded faceted styles gain nothing from a normal map; skip it.

## Verify in Studio
Unrun. Apply the baked normal map in a SurfaceAppearance on the imported low-poly, rotate a light around it and check for inverted bumps and seam lines.

Related: [[Reference - SurfaceAppearance PBR maps and texture limits]], [[Guide - UV unwrapping and palette textures for Roblox]], [[Guide - Vertex colours from Blender to Roblox]]
