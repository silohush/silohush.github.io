---
title: Recipe - Stylised low-poly weapon for Roblox Tools
type: recipe
region: blender
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/players/tools.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)", https://docs.blender.org/api/current/bpy.ops.object.html, https://docs.blender.org/api/current/bpy.types.Scene.html]
tags: [blender, weapon, tool, pivot, low-poly, brain/blender]
---
# Recipe - Stylised low-poly weapon for Roblox Tools

**Use when:** modelling a sword, axe, staff or blaster in Blender that a Roblox character will hold through a `Tool`.

## Key facts
- A `Tool` welds the part named `Handle` to the character's right hand. Only one part may be called `Handle`. `Tool.RequiresHandle` defaults to true; set it false only for tools with no held object.
- `Tool.Grip` (CFrame, default identity) is the offset between the Handle and the hand. `GripPos`, `GripForward`, `GripRight` and `GripUp` are hidden views of the same CFrame.
- With an identity Grip the Handle's own pivot sits in the hand, so the cheapest correct setup is: **put the mesh origin at the grip point in Blender** and leave `Grip` near identity.
- Budget (starting values): 300 to 800 triangles for a hand weapon, 1,200 for a hero item seen in first person. One material, one 256 or 512 texture, or vertex colours.
- Sizes (starting values, studs): one-handed sword 4 to 4.5 long, grip 1.1 long and 0.28 thick; greatsword 6 to 7; staff 6.

## Steps
1. **Block the silhouette** flat on the XZ plane: blade up +Z, cutting edge toward -Y (the character's front in Blender). Exaggerate: blade 1.3x wider and guard 1.5x wider than a real weapon, so it reads at 40 studs.
2. **Build from few pieces**: blade (a flattened diamond cross-section, 4 sides, tapered to a point), guard (a bevelled box), grip (a 6-sided cylinder), pommel (an icosphere at subdivision 1 or a small box). Join them into one object.
3. **Thickness**: the blade must stay at least 0.08 studs thick at the edge. Zero-thickness planes fail the watertight requirement and vanish edge-on.
4. **Shade flat**, or smooth with sharp edges only on the grip. Colour with a palette texture or corner vertex colours: steel light/dark pair, grip wrap, one accent.
5. **Glow strip** (rune or energy edge) as a second small mesh if it needs Neon material or its own colour; weld it to the Handle in Studio.
6. **Set the origin at the grip**: place the 3D cursor at the centre of the grip, one third of the way up from the pommel, then set origin to cursor. Apply rotation and scale first.
7. **Export** FBX or GLB with the settings in [[Reference - Blender FBX export settings for Roblox]].
8. **In Studio**: import, rename the MeshPart `Handle`, parent it to a `Tool`, set `CanCollide` false if it should not push things, and test in a play session. Tune `Tool.Grip` only for the residual rotation.

Unrun bpy helper (operators checked against the Blender 5.3 API docs):

```python
import bpy
from mathutils import Vector

def origin_to_grip(obj: bpy.types.Object, grip_world: Vector) -> None:
    """Apply rotation/scale, then move the object origin to the grip point."""
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.context.scene.cursor.location = grip_world
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
```

Luau, a Script inside the Tool (server), only if the imported pivot is off:

```lua
local tool = script.Parent
-- starting value: rotate the handle 90 degrees so the blade points forward out of the fist
tool.Grip = CFrame.new(0, 0, 0) * CFrame.Angles(math.rad(-90), 0, 0)
```

## Pitfalls
- The hand's grip direction is not the weapon's up axis. Expect to need one 90 degree rotation in `Grip`; work it out once per weapon family and reuse it.
- The importer has pivot options; if a model arrives with its pivot at the bounding-box centre, check the importer's pivot setting before re-exporting (see [[Reference - Studio 3D Importer settings]]).
- Several parts named `Handle` in one Tool: only one is used and the result is unpredictable.
- Unanchored extra parts not welded to the Handle fall off on equip.
- A default collision shape on a long blade drags against walls; use Box fidelity or `CanCollide = false`.
- Mirrored (negative scale) duplicates for left-hand versions flip normals. Apply scale and recalculate normals.

## Verify in Studio
Unrun. Equip on an R15 character: grip sits in the palm, blade direction correct in idle and during a swing, nothing clips the forearm, triangle count recorded from the MeshPart.

Related: [[Guide - Low-poly prop modelling workflow in Blender]], [[Reference - Blender to Roblox units, scale and axes]], Reference - Triangle and texture budgets by asset class (planned)
