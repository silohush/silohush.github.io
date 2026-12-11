---
title: Workflow - Procedural mesh and audit
type: workflow
region: 3d
status: implemented, audited, not imported, aesthetics low
verified: 2026-12-11
tags: [workflow, 3d, brain/parietal]
---
# Workflow - Procedural mesh and audit

**Status:** implemented, audited, not imported, aesthetics low

## Produces
A watertight faceted creature as `.glb` and `.obj`, a three-view turnaround PNG, params.json, and an audit JSON against the Roblox mesh budget.

## Needs
Python 3, numpy, matplotlib. Blender is NOT required for this path.

## Run
```
python3 Tools/shard_creature.py quadruped <outdir> --theme ice --seed 7
python3 Tools/mesh_audit.py <outdir>/quadruped_ice.glb --json <outdir>/quadruped_ice.audit.json
```

## Expected inputs
Archetype (`quadruped` or `serpent`), theme (`ice fire moss night gold`), seed, shard count.

## Accepted defaults
seed 7, ice, 210 shards. Units: 1 unit = 1 stud. Forward +X, up +Y, origin at the ground.

## Editable output
The generator script is the editable source. The `.glb` is the export. Hand editing needs Blender, which was not available.

## Import or install into the target tool
Studio: Asset Manager > Bulk Import the `.glb` or `.fbx`. Confirm scale and facing after import. Roblox export rules are in [[Roblox mesh, rig and texture limits - reference]].

## Validation steps (what actually ran, and what did not)
RAN: triangle budget (20,000), material count, watertight per welded shard, degenerate triangles, unit normals, UV range, skin influences, feet on ground, extent.
DID NOT RUN: Studio import, collision, scale feel, rig, skinning, texture. Aesthetic grade of the placeholder: low (reads as a spiky quadruped; head and silhouette are weak).

## Known-good example
`Examples/Mesh/wolf_ice/` and `Examples/Mesh/serpent_night/` (a materially different archetype).

## Recovery
Feet below ground: the audit reports it; adjust the paw frustum. Over budget: lower `--shards`. Wrong facing in Studio: rotate on import and record the correct axis here (open).

## Related
[[Style - Faceted shard creatures]], [[Workflow - Blender export]], [[Capability Index]]
