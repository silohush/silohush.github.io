---
title: Workflow - Polearm forge
type: workflow
region: blender
status: implemented, import unverified
verified: 2026-12-12
tags: [workflow, weapon, mesh, brain/blender]
---
# Workflow - Polearm forge

**Status:** implemented; geometry checked off-engine; not imported into Blender or Studio.

## Produces
`spear_NN.glb` and `.obj` per weapon (one mesh, 4 materials: shaft, trim, blade, glow), `sheet.png` (head close-ups of the whole set), `set.json` (head kind, palette, triangles, height, checks).

## Run
```
python3 Tools/polearm_forge.py <outdir> --count 12 --seed 4 [--palette gold|silver|jade|ember|void|bone] [--length 6]
python3 Tools/mesh_audit.py <outdir>/spear_01.glb
```
Six head kinds cycle: leaf, trident, crescent, winged, halberd, ringed; palettes cycle by index unless you force one.

## Validation
RAN (12 weapons, seed 4): triangle count 320 to 628, mesh_audit pass on all 12 (watertight per component, no degenerate triangles, unit normals, 4 materials, butt on origin), sheet inspected by eye.
DID NOT RUN: Blender, Studio import, Tool grip, collision, in-game look. No UVs: colours come from materials only, which suits the flat style; a texture would need UVs.

## Next steps
Import with [[Workflow - Blender export]] settings or straight as GLB per [[Reference - Studio 3D Importer settings]]; set the Tool grip ([[Recipe - Tool and weapon holds]]). Style: [[Style - Fantasy polearm set]]. Hand-modelling: [[Recipe - Stylised low-poly weapon for Roblox Tools]].
Lesson from building it: tiny tip radii (0.008) welded away in the audit and opened edges; keep tube ends at 0.02 studs or more.
