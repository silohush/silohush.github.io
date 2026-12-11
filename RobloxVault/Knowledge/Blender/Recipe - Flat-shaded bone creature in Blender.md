---
title: Recipe - Flat-shaded bone creature in Blender
type: recipe
region: blender
status: docs-read
verified: 2026-12-11
sources: [https://docs.blender.org/api/current/bpy.types.Mesh.html, https://docs.blender.org/api/current/bpy.types.BlendDataObjects.html, https://docs.blender.org/api/current/mathutils.html, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/specifications.md]
tags: [blender, creature, skeleton, low-poly, recipe, brain/blender]
---
# Recipe - Flat-shaded bone creature in Blender

**Use when:** modelling a skeleton warrior, bone dragon or ribcage beast in the flat-shaded two-tone look (the bone dragon variant in [[Style - Chunky faceted creatures]]).

## Key facts
- Building block: the **tapered box**, a box whose two ends have different cross-sections. 8 vertices, 12 triangles, closed. A bone is one tapered box plus two knuckle boxes: 36 triangles.
- Two tones per material family: a light face tone and a darker rim tone (about 25 to 35 percent darker, slightly more saturated). The rim goes on the faces that point down or inward and on the knuckle ends, so the form reads without lighting.
- One glow colour used in exactly two places (for example eye sockets and a chest core, or eyes and spine tips).
- Mesh objects: `Bone_Light`, `Bone_Dark`, `Glow` (three colours, three objects), or one object with a palette texture or corner-domain vertex colours.
- Flat shaded throughout. Sizes are starting values in studs.

## Steps
1. **Spine line first.** Draw the pose as a chain of 8 to 14 vertebra boxes (0.5 x 0.35 x 0.4 each, gaps of 0.08). An S-curve for a dragon, upright for a humanoid. The spine is the silhouette; get it right before anything else.
2. **Skull** from three pieces: cranium (tapered box, wide back to narrow snout), jaw (flat tapered box, separate so it can open), brow ridge or horns. Eye sockets are inset faces pushed in 0.15, with a glow box set inside.
3. **Ribs**: tapered boxes 0.12 thick bent in two or three segments, 4 to 6 pairs, mirrored on X. Shorten them toward the tail. Leave visible gaps (at least one rib thickness) so the background shows through.
4. **Limbs**: each long bone tapers from 0.35 at the joints to 0.2 mid-shaft (make it from two tapered boxes meeting at the thin middle). Joints get a knuckle box 20 percent wider than the bone end. Hands and feet: three wedge claws each.
5. **Two-tone pass**: select downward and inward faces plus knuckles and assign the dark tone (separate object, palette cell or vertex colour). Keep the split crisp along existing edges; never add edges just for colour.
6. **Glow**: sockets and the second accent only. Add nothing that glows on the limbs.
7. **Shade flat**, apply transforms, origin at ground level under the pelvis, facing -Y.
8. **Rig rigidly**: each bone box follows one armature bone with weight 1. The gaps between pieces hide the lack of deformation, which makes this style cheap to animate.

Budget for a 2,000 triangle bone dragon: spine and tail 14 x 12 = 170; skull and jaw 250; ribs 12 x 36 = 430; four limbs 4 x 150 = 600; claws 150; wings (finger bones only, no membrane) 300; glow 40; reserve 60.

Unrun bpy helper (calls checked against the Blender 5.3 API docs):

```python
import bpy
from mathutils import Matrix, Vector

def tapered_box(name: str, length: float, start=(0.35, 0.35), end=(0.2, 0.2), matrix: Matrix | None = None) -> bpy.types.Object:
    """Closed box along +Z from z=0 to z=length; start/end are (width_x, depth_y)."""
    sx, sy = start[0] / 2, start[1] / 2
    ex, ey = end[0] / 2, end[1] / 2
    verts = [
        (-sx, -sy, 0), (sx, -sy, 0), (sx, sy, 0), (-sx, sy, 0),
        (-ex, -ey, length), (ex, -ey, length), (ex, ey, length), (-ex, ey, length),
    ]
    faces = [
        (3, 2, 1, 0),              # bottom, faces -Z
        (4, 5, 6, 7),              # top, faces +Z
        (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
    ]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces, shade_flat=True)
    if matrix is not None:
        mesh.transform(matrix)
    mesh.validate()
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj

# Example: a femur angled 20 degrees forward at the hip position
# tapered_box("Femur_L", 1.4, matrix=Matrix.Translation(Vector((0.6, 0, 2.2))) @ Matrix.Rotation(3.4907, 4, 'X'))
```

## Pitfalls
- `Mesh.transform` with a negative-scale (mirroring) matrix inverts normals, as the API page warns. Mirror with a modifier or flip afterwards with `mesh.flip_normals()`.
- Bones thinner than about 0.15 studs disappear at mobile resolution beyond 60 studs. Thicken, do not add detail.
- Too many ribs or vertebrae become a grey blur. Fewer, bigger pieces.
- Wing membranes as single planes need DoubleSided and transparency sorting; leave wings as bare finger bones or give membranes thickness.
- Two tones done with lighting-dependent shading (smooth normals) are lost in dark maps. Bake the tones into colour.

## Verify in Studio
Unrun. Check the silhouette against a bright and a dark skybox, confirm gaps between ribs stay visible at 100 studs, and record the triangle count.

Related: [[Recipe - Chunky block-beast in Blender]], [[Guide - Vertex colours from Blender to Roblox]], [[Guide - Rigging in Blender for Roblox skinned meshes]]
