---
title: Guide - Fast weight painting for Roblox rigs
type: guide
region: blender
status: docs-read
verified: 2026-12-11
sources: [https://docs.blender.org/manual/en/latest/sculpt_paint/weight_paint/editing.html, https://docs.blender.org/api/current/bpy.ops.object.html, https://docs.blender.org/api/current/bpy.types.ToolSettings.html, https://docs.blender.org/api/current/bpy.types.MeshVertex.html, https://docs.blender.org/api/current/bpy.types.VertexGroupElement.html, https://docs.blender.org/api/current/bpy.types.VertexGroup.html, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/specifications.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/skin-a-simple-mesh.md]
tags: [blender, weights, skinning, rigging, brain/blender]
---
# Guide - Fast weight painting for Roblox rigs

**Use when:** a bound mesh deforms badly, or weights need cleaning to meet Roblox's four-influence rule before export.

## Key facts
- Roblox allows at most **4 bone influences per vertex**. Blender does not enforce this; the **Limit Total** operator does (`bpy.ops.object.vertex_group_limit_total`, default `limit=4`).
- Weights per vertex should sum to 1. **Normalize All** (`vertex_group_normalize_all`) fixes sums; the tool setting `use_auto_normalize` keeps them at 1 while painting.
- **Clean** (`vertex_group_clean`) removes assignments at or below a threshold; `keep_single=True` stops it from leaving a vertex with no group.
- **Mirror** (`vertex_group_mirror`) copies weights to the opposite side. The Blender manual says it only works when the rest pose is symmetrical across X; `use_topology` handles meshes that are not exactly symmetric.
- **Smooth** (`vertex_group_smooth`: `factor`, `repeat`, `expand`) blends weights between neighbours.
- **Quantize** (`vertex_group_quantize`, default `steps=4`) snaps weights to steps, which suits low-poly joints.
- A vertex group only deforms if its name equals a bone name exactly.
- On faceted low-poly meshes every vertex matters; typing weights for selected vertices in Edit Mode is faster and cleaner than brush painting.

## How to do it
The quick path for a low-poly creature (5 to 15 minutes):

1. Bind with automatic weights (see [[Guide - Rigging in Blender for Roblox skinned meshes]]).
2. Pose a test: rotate every joint 45 to 60 degrees in Pose Mode and key it, so you can scrub between rest and stress pose while fixing.
3. **Rigid parts first.** Select the vertices of anything that must not bend (skull, horns, armour plates, claws) in Edit Mode, assign weight 1.0 to their one bone, and remove them from all other groups. This removes most automatic-weight errors at once.
4. **Joints by loop.** At each joint, give the loop on the parent side 1.0 to the parent, the loop on the child side 1.0 to the child, and the loop at the joint 0.5 / 0.5. Low-poly joints rarely need more than these three values.
5. Paint only where a loop rule fails (shoulders, hips, tail base). Use a brush at strength 0.3 (starting value) with Auto Normalize on and X symmetry on.
6. Mirror left to right if you worked one side only.
7. Clean up in this order: Clean at 0.01 with Keep Single, Limit Total 4, Normalize All.
8. Run the audit below; fix anything it reports.
9. Scrub the stress pose again, then clear the pose before export.

Unrun bpy (operators and types checked against the Blender 5.3 API docs; the `group_select_mode='ALL'` value is recall, the docs list the parameter as a string without its values):

```python
import bpy

def weight_report(obj: bpy.types.Object, max_influences: int = 4, tol: float = 0.01) -> dict:
    over, unweighted, bad_sum = [], [], []
    for v in obj.data.vertices:
        weights = [g.weight for g in v.groups if g.weight > 0.0]
        if not weights:
            unweighted.append(v.index)
        elif len(weights) > max_influences:
            over.append(v.index)
        elif abs(sum(weights) - 1.0) > tol:
            bad_sum.append(v.index)
    return {"over_limit": over, "unweighted": unweighted, "not_normalised": bad_sum}

def cleanup_weights(obj: bpy.types.Object) -> None:
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.vertex_group_clean(group_select_mode='ALL', limit=0.01, keep_single=True)
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
```

`weight_report` counts every vertex group, including non-bone groups used for masks. Delete helper groups before export or filter by bone names.

## Pitfalls
- Limit Total run after Normalize All leaves sums below 1. Always normalise last.
- `lock_active=True` (the default) keeps the active group unchanged during Normalize All, which surprises scripts. Pass `False` for a plain normalise.
- Unweighted vertices stay at the rest position and stretch into spikes when the rig moves. The report's `unweighted` list must be empty.
- Vertices weighted to the root bone break the rule that the root has no influences.
- Mirroring with an asymmetric mesh silently skips vertices. Check the far side after mirroring.
- Smoothing weights on a faceted creature makes joints look rubbery. Keep hard 0 / 0.5 / 1 steps for this style.
- Weights look right in Blender with 6 influences and wrong in Studio with 4. Limit before judging.

## Verify in Studio
Unrun. Import, open the Animation Editor, rotate each joint to the same stress pose and compare with Blender; any difference points at influence limits or dropped bones.

Related: [[Guide - Rigging in Blender for Roblox skinned meshes]], Guide - Blender animation export to Roblox (planned), Checklist - Blender pre-export and Roblox post-import QA (planned)
