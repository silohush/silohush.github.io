---
title: Guide - Rigging in Blender for Roblox skinned meshes
type: guide
region: blender
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/specifications.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/rigging.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/rig-a-simple-mesh.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/avatar/character-bodies/specifications.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/importer.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)", https://docs.blender.org/api/current/bpy.types.ArmatureEditBones.html, https://docs.blender.org/api/current/bpy.types.EditBone.html, https://docs.blender.org/api/current/bpy.types.ArmatureModifier.html, https://docs.blender.org/api/current/bpy.ops.object.html]
tags: [blender, rigging, armature, skinning, bones, brain/blender]
---
# Guide - Rigging in Blender for Roblox skinned meshes

**Use when:** a creature, character or prop needs an armature in Blender that imports into Studio as a skinned MeshPart with `Bone` instances.

## Key facts
- Roblox general mesh rules for rigs: at most **4 bone influences per vertex**; a **root bone at 0,0,0 that influences no vertices**; bones "frozen" (scale 1, rotation 0 on the armature object). The pages read state no maximum bone count.
- Blender bones import as `Bone` instances (a subclass of `Attachment`) parented under the MeshPart; animation writes `Bone.Transform`. Bones do not move collision geometry.
- The importer's Rig Type is auto-detected: R15, Custom or No Rig. **Keep Zero Influence Bones** is off by default, so bones that skin nothing are dropped. Turn it on if scripts or attachments need helper bones.
- R15 characters need the exact bone names and hierarchy: `Root > HumanoidRootNode > LowerTorso > UpperTorso > Head`, arms `LeftUpperArm > LeftLowerArm > LeftHand` under UpperTorso, legs `LeftUpperLeg > LeftLowerLeg > LeftFoot` under LowerTorso (and the Right equivalents), facing +Z and up +Y in the file. See [[Reference - R15 rig map and joint axes]].
- Two rig styles. **Rigid**: each mesh piece follows one bone at weight 1 (right for faceted and blocky creatures). **Skinned**: one mesh, blended weights at joints.
- Roblox's own tutorials use "Armature Deform > With Automatic Weights" as the starting bind.

## How to do it
1. Finish and freeze the mesh first: apply scale and rotation, origin at ground centre, facing -Y in Blender.
2. Add an armature at the world origin. First bone `Root`, head at 0,0,0, pointing up, deform off or simply unweighted.
3. Build the chain from the pelvis outward. Keep the count low (starting values: 12 to 20 for a quadruped, 25 for a dragon with wings and jaw). Place joints exactly at the mesh's joint gaps.
4. Name bones for the right and left sides with `.L` / `.R` or `Left` / `Right` consistently so mirroring tools work; names become the `Bone` names scripts will look up.
5. Symmetrize the armature (`bpy.ops.armature.symmetrize`) instead of placing both sides by hand.
6. Bind: automatic weights for skinned meshes, or one vertex group per piece for rigid rigs (code below).
7. Clean weights: normalise, limit to 4, remove tiny weights (see [[Guide - Fast weight painting for Roblox rigs]]).
8. Apply the armature object's own transforms so its scale is 1 and rotation 0. Test by rotating every bone in Pose Mode, then clear the pose.
9. Export FBX with Armature and Mesh selected, Add Leaf Bones off, Only Deform Bones off if helper bones must survive.

Unrun bpy (calls checked against the Blender 5.3 API docs):

```python
import bpy

def build_armature(name: str, bones: list[tuple[str, tuple, tuple, str | None]]) -> bpy.types.Object:
    """bones: (bone_name, head_xyz, tail_xyz, parent_name or None), parents listed first."""
    arm = bpy.data.armatures.new(name)
    obj = bpy.data.objects.new(name, arm)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')          # edit_bones exist only in Edit Mode
    for bone_name, head, tail, parent in bones:
        eb = arm.edit_bones.new(bone_name)
        eb.head, eb.tail = head, tail
        if parent:
            eb.parent = arm.edit_bones[parent]
            eb.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    return obj

def bind_rigid(mesh_obj: bpy.types.Object, arm_obj: bpy.types.Object, bone_name: str) -> None:
    """Every vertex of mesh_obj follows one bone at weight 1."""
    group = mesh_obj.vertex_groups.new(name=bone_name)
    group.add(list(range(len(mesh_obj.data.vertices))), 1.0, 'REPLACE')
    mod = mesh_obj.modifiers.new("Armature", 'ARMATURE')
    mod.object = arm_obj
    mesh_obj.parent = arm_obj

# rig = build_armature("Rig", [("Root", (0,0,0), (0,0,0.5), None),
#                              ("Hips", (0,0,2.0), (0,0,2.6), "Root"),
#                              ("Spine", (0,0,2.6), (0,0,3.4), "Hips")])
```

Rigid pieces can be joined into one mesh after binding; the vertex groups keep each piece on its bone. For skinned binding, select the mesh, then the armature, and call `bpy.ops.object.parent_set(type='ARMATURE_AUTO')`.

## Pitfalls
- Root bone weighted to vertices, or not at the origin: the rig imports offset or fails avatar validation.
- Armature object scaled (0.01 from an FBX round trip): bones import at the wrong size. Apply scale on the armature and the mesh.
- More than 4 influences after automatic weights: the extra weights are dropped and joints deform differently in Studio than in Blender.
- Leaf bones on export add a useless `_end` bone per chain.
- Zero-influence bones (attachment helpers, IK targets) vanish unless Keep Zero Influence Bones is on. Do not export IK targets and control bones at all; bake to deform bones.
- Bone names changed after animations were made: tracks are matched by name and stop playing.
- The Roblox performance guide says skinned MeshParts in a Model without a Humanoid are grouped into spatial render clusters that are rebuilt whenever they move. Crowds of moving custom rigs need profiling; static rigs with an `AnimationController` are the cheap case.

## Verify in Studio
Unrun. After import, expand the MeshPart and count the `Bone` instances, rotate one with the Animation Editor, and confirm the root sits at the model pivot.

Related: [[Guide - Fast weight painting for Roblox rigs]], Guide - Blender animation export to Roblox (planned), [[Pipeline - Blender to Roblox animation]]
