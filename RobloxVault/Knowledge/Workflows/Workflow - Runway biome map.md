---
title: Workflow - Runway biome map
type: workflow
region: world
status: implemented, Luau unverified
verified: 2026-12-11
tags: [workflow, world, brain/world]
---
# Workflow - Runway biome map

**Status:** implemented, Luau unverified

## Produces
A themed runway map: `layout.json`, `plan.png`, `build_runway.luau` (lane, Neon strips, checker tiles, skyline, props, spawn, fog).

## Run
```
python3 Tools/runway_map.py <outdir> --theme frost --length 640 --seed 3     # themes frost pine ember grass brick candy night redlime; --lane flat|checker
```

## Validation
RAN: lane clear of props, density 8 to 24 per 100 studs, left and right balance, landmark gap at most 170 studs, estimated parts under 6,000, few props dropped after re-rolls.
DID NOT RUN: Studio build, playtest, performance, lighting look. Fog and brightness values are starting points.

## Import
Paste `build_runway.luau` into the command bar of an empty place. Replace the block props with models from [[Workflow - Voxel forge]] by editing the `B[...]` builders.

## Examples
`Examples/Runway/` has frost, pine, ember, grass, brick, candy, night and redlime (seed 3, 93 props each, all rule checks pass). The five newer themes come from clip 13638 in [[Intake log - batch 5]]; their Luau builders were not run.

Style: [[Style - Runway biome map]]. Related: [[Workflow - Map blockout]], [[Capability Index]].
