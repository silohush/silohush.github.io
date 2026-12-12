---
title: Hub - Blender
type: hub
region: 3d
status: generated
verified: 2026-12-11
tags: [hub, blender, brain/blender]
---
# Hub - Blender

Modelling, UVs, rigs, export, import, budgets, voxel and procedural meshes. **29 notes.** Written by `Tools/hubs.py`; do not edit by hand.

## Start here
- Skill: `model-3d`.
- Tools: `Tools/voxel_forge.py` ([[Workflow - Voxel forge]]), `Tools/shard_creature.py`, `Tools/mesh_audit.py`.
- Search: `python3 Tools/find.py "<words>" --hub blender`

## Workflows (tools that run)
- [[Workflow - Blender export]]
- [[Workflow - Polearm forge]]
- [[Workflow - Procedural mesh and audit]]
- [[Workflow - Voxel forge]]

## References
- [[Reference - Blender FBX export settings for Roblox]] `docs-read` - writing or reviewing an FBX export, by hand or with `bpy.ops.export_scene.fbx`.
- [[Reference - Blender glTF and GLB export for Roblox]] `docs-read` - choosing glTF over FBX, or scripting `bpy.ops.export_scene.gltf`.
- [[Reference - Blender modifiers for game assets]] `docs-read` - setting up a non-destructive stack for a prop or creature, or adding modifiers from a script.
- [[Reference - Blender to Roblox units, scale and axes]] `docs-read` - setting up a .blend for Roblox, or a model arrives the wrong size or facing the wrong way.
- [[Reference - MeshPart properties and Part vs MeshPart vs Union]] `docs-read` - configuring an imported mesh, or choosing between primitive Parts, an imported MeshPart and a Studio union.
- [[Reference - Studio 3D Importer settings]] `docs-read` - importing an .fbx, .gltf/.glb or .obj through File > Import and deciding each option.
- [[Reference - SurfaceAppearance PBR maps and texture limits]] `docs-read` - authoring or sizing textures for a MeshPart, or deciding between `TextureID` and a `SurfaceAppearance`.
- [[Roblox mesh, rig and texture limits - reference]] `docs-read`

## Guides
- [[Guide - Baking AO and normal maps in Blender]] `docs-read` - transferring detail from a high-poly model to a low-poly game mesh, or baking shading into a colour map or vertex colours.
- [[Guide - Blender shading, normals and faceted looks]] `docs-read` - a model must look faceted (shard, chunky, voxel styles), or smooth with crisp edges, and when estimating what that costs in vertices.
- [[Guide - Fast weight painting for Roblox rigs]] `docs-read` - a bound mesh deforms badly, or weights need cleaning to meet Roblox's four-influence rule before export.
- [[Guide - Low-poly prop modelling workflow in Blender]] `docs-read` - building a game prop (crate, lamp, sign, chest, barrel) by hand or planning the same steps for a script.
- [[Guide - Modular environment kits for Roblox]] `docs-read` - building walls, floors, roofs, trims and props in Blender that must snap together cleanly in Studio.
- [[Guide - Rigging in Blender for Roblox skinned meshes]] `docs-read` - a creature, character or prop needs an armature in Blender that imports into Studio as a skinned MeshPart with `Bone` instances.
- [[Guide - UV unwrapping and palette textures for Roblox]] `docs-read` - a mesh needs a texture, or a flat-colour style should use one tiny shared texture instead of many materials.
- [[Guide - Vertex colours from Blender to Roblox]] `docs-read` - colouring a low-poly mesh without a texture, or adding baked shading to one.

## Recipes
- [[Recipe - Chunky block-beast in Blender]] `docs-read` - modelling a toy-like creature from bevelled boxes and wedges with bolted armour, as in Style - Chunky faceted creatures.
- [[Recipe - Faceted shard creature in Blender]] `docs-read` - building a pet, mount or boss in the layered crystal-plate look described in Style - Faceted shard creatures.
- [[Recipe - Flat-shaded bone creature in Blender]] `docs-read` - modelling a skeleton warrior, bone dragon or ribcage beast in the flat-shaded two-tone look (the bone dragon variant in Style - Chunky faceted crea
- [[Recipe - Low-poly tree, rock and foliage kit]] `docs-read` - a map needs natural dressing (trees, rocks, bushes, grass tufts) that is cheap to render and does not look copy-pasted.
- [[Recipe - Stylised low-poly weapon for Roblox Tools]] `docs-read` - modelling a sword, axe, staff or blaster in Blender that a Roblox character will hold through a `Tool`.

## Styles
- [[Style - Faceted shard creatures]] `docs-read`

## Examples (with evidence)
- [[Example - Polearm set]]
- [[Example - Shard creatures]]
- [[Example - Voxel creature and props]]

Back to [[Hubs Index]] and [[Home]].
