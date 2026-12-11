---
title: Workflow - Voxel forge
type: workflow
region: 3d
status: implemented, checked off-engine
verified: 2026-12-11
tags: [workflow, 3d, brain/parietal]
---
# Workflow - Voxel forge

**Status:** implemented, checked off-engine

## Produces
A voxel creature or prop from a JSON part spec: `.glb` with vertex colours (glow as a second material), a Luau Part builder, a lit three-view render, a report.

## Run
```
python3 Tools/voxel_forge.py build Examples/Voxel/frost_ram/frost_ram.spec.json <outdir>
python3 Tools/voxel_forge.py prop pine <outdir> --seed 3 --theme snow      # pine, round_tree, bush, rock, crystal; themes snow, autumn, lava
```

## Inputs and defaults
Spec: size in voxels, `voxel_studs`, palette, emissive names, parts (ellipsoid, box, capsule, sweep; `mirror`, `op: sub`, `op: recolor`), paint rules (top, speckle, band). Write the spec from the brief and the style note; that is the creative step. +X forward, +Y up.

## Import
Pets and anything that moves: import the `.glb` as a MeshPart. Static scenery may use `<name>_parts.luau`. Vertex-colour import and stud texture are unverified.

## Validation
RAN: triangles within 20,000, touches ground, palette size, glow present, symmetric occupancy, single piece (stray voxels are removed and counted), three-view render inspected.
DID NOT RUN: Studio import, rig, animation, in-game scale.

## Known-good examples
`Examples/Voxel/frost_ram/` (7,572 triangles) and `Examples/Voxel/props/` (seven props).

## Recovery
Floating bits: thin diagonal capsule tips; raise the tip radius. Slab-like straps: use `op: recolor`. Legs vanish on dark backgrounds: lighten the dark family. Over budget: lower resolution or raise `voxel_studs`.

Style: [[Style - Voxel stud creatures]]. Index: [[Capability Index]].
