---
name: model-3d
description: Create Roblox-ready 3D assets (props, kits, creatures, vehicles, accessories) with budgets, export and preview. Use when a brief needs a mesh or model.
argument-hint: ""
---
# model-3d
Read `Knowledge/3D/Roblox mesh, rig and texture limits - reference.md` and the style note for the brief (`Styles/`).
- Procedural path with no Blender: `Tools/shard_creature.py`, audit with `Tools/mesh_audit.py --profile Tools/profiles/roblox_mesh.json`. Workflow: `Knowledge/Workflows/Workflow - Procedural mesh and audit.md`.
- Blender path: `Tools/blender/export_roblox_fbx.py` (unverified until Blender runs). Workflow: `Knowledge/Workflows/Workflow - Blender export.md`.
- Always: scale (1 unit = 1 stud), axes, origin on the ground, normals, UVs 0-1, one material per mesh, frozen transforms, 4 influences max. Render three views. Import in Studio when available and record the result.
- Style profile first if the style is new: use `style-research`.
- Voxel pets, props and foliage: `Tools/voxel_forge.py` with a part spec; read `Styles/Style - Voxel stud creatures.md` and `Knowledge/Workflows/Workflow - Voxel forge.md`. Look at the three-view render before delivering.
- Knowledge first: open `Knowledge/Hubs/Hub - Blender.md`, or run `python3 Tools/find.py "<words from the brief>" --hub blender`, and read the best matches (their Key facts and Pitfalls) before producing anything.

- Weapon sets (spears, polearms): `python3 Tools/polearm_forge.py <outdir> --count 12`, then `Tools/mesh_audit.py` on each GLB. See [[Workflow - Polearm forge]] and [[Style - Fantasy polearm set]].
