---
title: Recipe - Chunky block-beast in Blender
type: recipe
region: blender
status: docs-read
verified: 2026-12-11
sources: [https://docs.blender.org/api/current/bmesh.ops.html, https://docs.blender.org/api/current/bmesh.types.html, https://docs.blender.org/api/current/bpy.types.Mesh.html, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/specifications.md]
tags: [blender, creature, chunky, bevel, recipe, brain/blender]
---
# Recipe - Chunky block-beast in Blender

**Use when:** modelling a toy-like creature from bevelled boxes and wedges with bolted armour, as in [[Style - Chunky faceted creatures]].

## Key facts
- Every form is a bevelled box, a wedge or a hex prism. No curves. Flat shading.
- Four flat colours plus one small glow: body, armour, extremities, teeth or bone; eyes glow. One mesh object per colour, or one object with a palette texture ([[Guide - UV unwrapping and palette textures for Roblox]]).
- Details are geometry: plates, bolts, bands, square holes.
- Triangle arithmetic: plain box 12; box with every edge bevelled by 1 segment 44 (6 faces + 12 edge strips + 8 corner triangles); wedge 8; six-sided bolt with caps 20 (12 sides + 2 x 4 cap triangles) or 16 if the hidden cap is deleted.
- All sizes below are starting values in studs for a creature about 6 studs long.

## Steps
1. **Proportions first, as plain boxes.** Head and jaw 40 percent of the length, forelegs thick (1.2 x 1.2 x 2.0), hindquarters small (60 percent of the shoulder width), ears or horns oversized. Lower jaw is its own box hinged at the back so it can open.
2. **Bevel** with one segment. Width 0.08 to 0.12 on big body boxes, 0.04 on small pieces. Same width across the whole model so it reads as one toy. Do not bevel edges hidden by another box.
3. **Wedges** for snout slope, toes, ear tips, tail segments: a box with one top edge merged down, or a 6-vertex prism.
4. **Armour plates**: boxes 0.15 to 0.2 thick sitting 0.05 above the body, bevel 0.04. Square holes are inset faces pushed in 0.1 (no boolean needed). Bands are thin boxes wrapped around limbs with a 0.03 gap.
5. **Bolts**: six-sided cylinder, radius 0.12, height 0.08, on plate corners. Budget 8 to 16 bolts; more is noise at game distance.
6. **Teeth**: four-sided pyramids or wedges, alternating two sizes, upper and lower rows offset so they interlock.
7. **Glow**: two small boxes for eyes set 0.03 into the head; Neon in Studio.
8. **Shade flat**, apply transforms, origin on the ground between the feet, facing -Y.
9. **Review against the concept** (below) before rigging.

Budget for a 2,400 triangle beast: body boxes 500, head and jaw 450, legs 500, armour 450, bolts 250, teeth 150, glow 30, reserve 70.

**Concept-to-model comparison.** The style note's rule is that any silhouette difference is a defect.
1. Decide the three cameras once and keep them: front, side, three-quarter right, orthographic, same ortho scale, same image size, plain dark background. Use the script in Recipe - Headless three-view turnaround render (planned).
2. Crop the concept sheet into the same three views at the same pixel height.
3. Place each pair side by side, then overlay at 50 percent opacity. Check in this order: outline, proportion of head to body, position of the largest details, colour blocks.
4. Fix the model, rerender with the same script, repeat. Keep the image pairs in the project folder as evidence.

Unrun bmesh helper for a bevelled box (calls checked against the Blender 5.3 API docs):

```python
import bpy, bmesh

def bevelled_box(name: str, size=(2.0, 1.0, 1.0), location=(0.0, 0.0, 0.0), bevel: float = 0.08) -> bpy.types.Object:
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts[:])
    if bevel > 0.0:
        bmesh.ops.bevel(
            bm, geom=bm.edges[:], offset=bevel, offset_type='OFFSET',
            segments=1, profile=0.5, affect='EDGES', clamp_overlap=True,
        )
    bmesh.ops.translate(bm, vec=location, verts=bm.verts[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.shade_flat()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj
```

## Pitfalls
- Bevel width larger than half the shortest edge collapses or overlaps; `clamp_overlap=True` limits it but changes the look. Keep small parts above 3 x the bevel width.
- Separate overlapping boxes are fine and expected for this style; do not boolean them together (booleans create n-gons and long thin triangles).
- Bolts as separate objects multiply instance count. Join each colour group into one object before export.
- Plates that touch the body exactly z-fight. Either sink them 0.02 in or float them 0.05 above.
- Jaw, ears and limbs that will animate must stay separate boxes with clean pivots, or be skinned with rigid weights ([[Guide - Fast weight painting for Roblox rigs]]).
- `bmesh.ops.bevel` argument `affect` defaults to `'VERTICES'` in bmesh, unlike the modifier.

## Verify in Studio
Unrun. After import compare the three Studio screenshots with the three Blender renders; flat shading and bevel highlights should match. Record the imported triangle count.

Related: [[Style - Chunky faceted creatures]], [[Recipe - Flat-shaded bone creature in Blender]], [[Reference - Blender modifiers for game assets]]
