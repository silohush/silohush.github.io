---
title: Workflow - Map blockout
type: workflow
region: world
status: implemented, Luau unverified
verified: 2026-12-11
tags: [workflow, world, brain/parietal]
---
# Workflow - Map blockout

**Status:** implemented, Luau unverified

## Produces
A seeded playable blockout (cave, dungeon or arena): layout JSON, top-down overview PNG, a Luau builder, and verified reachability.

## Needs
Python 3, numpy, matplotlib.

## Run
```
python3 Tools/map_blockout.py cave <outdir> --seed 4 --min-width-studs 8
```

## Expected inputs
Kind, seed, grid size, cell size in studs, minimum passage width in studs.

## Accepted defaults
64 by 48 cells of 4 studs, passage width 8 studs (assumption for a standard character; measure with the real avatar).

## Editable output
`layout.json` is the source. `build_blockout.luau` makes Parts: a floor, merged wall strips, a SpawnLocation and a Neon goal.

## Import or install into the target tool
Paste `build_blockout.luau` into the command bar in an empty place, then replace Parts with modular kits (see [[World building basics]]).

## Validation steps (what actually ran, and what did not)
RAN: goal reachable, route length, passage clearance along a clearance-weighted route (with an automatic carve and recheck), floor ratio, landmark spacing.
DID NOT RUN: Studio playtest, camera clearance, streaming, mobile performance, pacing.

## Known-good example
`Examples/Map/procedural_cave/`, `Examples/Map/crypt/`, `Examples/Map/arena/`.

## Recovery
Unreachable goal: rerun with another seed. Clearance fail after 6 repairs: raise the grid size or lower passage width. Builder error: it uses Luau generalized syntax only for plain loops; check the command bar output.

## Related
[[Capability Index]]
