---
title: Reference - Studio 3D Importer settings
type: reference
region: blender
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/importer.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/parts/meshes.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/blender.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [studio, importer, mesh, settings, brain/blender]
---
# Reference - Studio 3D Importer settings

**Use when:** importing an .fbx, .gltf/.glb or .obj through File > Import and deciding each option.

## Key facts
The option groups depend on what is selected in the preview hierarchy. Defaults are from the Importer page. The property names in brackets are the matching `RootImportData` / `MeshImportData` members in the API dump (plugin-side objects; listed so presets and logs can be read).

**File General** (root selected)
| Option | Default | Effect |
|---|---|---|
| Name | file name | asset name |
| Import Only As Model [`ImportAsModelAsset`] | on | one Model asset; off uploads every child mesh as its own asset |
| Upload to Roblox [`AddModelToInventory`] | on | off = local test import, nothing added to Toolbox or Asset Manager |
| Import as Package [`ImportAsPackage`] | off | inserts as a package |
| Creator | you | set the group for group-owned games |
| Add to Workspace [`InsertInWorkspace`] | on | also grants the open place permission to use the asset |
| Insert Using Scene Position [`InsertWithScenePosition`] | off | on keeps the Blender world position |
| Keep Zero Influence Bones [`KeepZeroInfluenceBones`] | off | off removes bones that skin nothing |
| Set Pivot to Scene Origin [`UseSceneOriginAsPivot`] | on | model pivot = file origin |
| Anchored [`Anchored`] | off | anchors every MeshPart; disabled for rigs and avatars |
| Uses Cage [`UsesCages`] | on if cages detected | converts `_InnerCage` / `_OuterCage` meshes to WrapLayer / WrapTarget |

**Rig General** (rig data present)
- Rig Type [`RigType`]: R15, Custom, No Rig; auto-detected. `Enum.RigType` has R15, CustomHumanoid, Custom, None.
- Rig Scale [`RigScale`] (R15 only): Default (Classic), Rthro (Normal), Rthro Narrow (Slender).
- Validate UGC Body: opens Avatar Setup after import.

**File Transform**: World Forward [`WorldForward`] default Front; World Up [`WorldUp`] default Top.

**File Geometry**
- Scale Unit [`ScaleUnit`] default Studs (`Enum.MeshScaleUnit`: Stud, Meter, CM, MM, Foot, Inch).
- Merge Meshes [`MergeMeshes`] default off: on produces one MeshPart instead of a Model.
- Invert Negative Faces [`InvertNegativeFaces`] default off.
- Read-only file dimensions and polygon count [`FileDimensions`, `PolygonCount`].

**Object General** (child selected): Name; Anchored (off); Use Imported Pivot [`UseImportedPivot`] (on).

**Object Geometry**: Make Double Sided [`DoubleSided`] (off, costs more to render); Ignore Vertex Colors [`IgnoreVertexColors`] (off); per-object dimensions and polygon count.

Auto-conversions by object name: `_Att` suffix becomes `Attachment`; `_OuterCage` alone becomes `WrapTarget`; `_InnerCage` plus `_OuterCage` becomes `WrapLayer`; a head with facial animation data gets `FaceControls`.

Presets: Studio Default, Last Imported, plus saved ones (Save as new, Set as default). Right-click a queue row > Apply settings to all for batches.

## Steps
1. File > Import, pick the file. Read the warning and error icons in the hierarchy first; errors block import.
2. Root node: check file dimensions against the expected stud size, and the polygon count against the budget.
3. Set Scale Unit, World Forward / Up, Anchored (on for static props), Merge Meshes (on only when the model should be one part).
4. Each child: check polygon count (20,000 triangle limit per mesh), Double Sided only for cards, pivot choice.
5. While iterating, turn Upload to Roblox off to avoid filling the inventory.
6. Import, then right-click > Find in Workspace or Copy asset ID.

## Pitfalls
- The task brief's "invert normals" option is named **Invert Negative Faces** and it only targets negatively oriented faces; it is not a general flip. Fix normals in Blender.
- Asset Manager bulk import does not handle rigs, skinning, animation, accessories or facial data. Use File > Import for those.
- The Importer does not de-duplicate meshes: fifty copies of one rock in a scene file become fifty assets. Import one, duplicate in Studio.
- Merge Meshes removes the per-part pivots and gives one collision shape; do not use it on anything animated by parts.
- Insert Using Scene Position is off by default, so the model lands near the camera, not at Blender's origin.

## Verify in Studio
Unrun. Confirm on first use that the option names and defaults above match the installed Studio build, and note any that moved.

Related: [[Reference - Blender to Roblox units, scale and axes]], [[Reference - MeshPart properties and Part vs MeshPart vs Union]], Checklist - Blender pre-export and Roblox post-import QA (planned)
