---
title: Workflow - VFX preset check
type: workflow
region: vfx
status: implemented, Luau unverified
verified: 2026-12-11
tags: [workflow, vfx, brain/occipital]
---
# Workflow - VFX preset check

**Status:** implemented, Luau unverified

## Produces
A staged effect preset validated against Roblox emitter limits and tiered particle budgets, plus a generated Luau module that builds the emitters.

## Needs
Python 3.

## Run
```
python3 Tools/vfx_check.py check Examples/VFX/ice_burst.preset.json
python3 Tools/vfx_check.py luau Examples/VFX/ice_burst.preset.json Examples/VFX/ice_burst.luau
```

## Expected inputs
A preset JSON with stages (anticipation, core, cleanup), rates or bursts, lifetimes, sizes, colors, quality tiers, concurrency, test backgrounds.

## Accepted defaults
Budgets low 150, mid 400, high 1200 live particles (assumptions). Rate caps 100 low, 400 otherwise (official limits for mobile-class and desktop).

## Editable output
Preset JSON and the generated `.luau`.

## Import or install into the target tool
Put the `.luau` in a ModuleScript under ReplicatedStorage, call `build(parent, tier)` then `play(made, seconds)`. Pick the tier from device or a setting.

## Validation steps (what actually ran, and what did not)
RAN: budgets per tier, rate and lifetime caps, required stages on low, monotonic tiers, core color contrast against four backgrounds (minimum 1.5), stage roles present. Two contrast failures on a light snow background were found and repaired by darkening core colors.
DID NOT RUN: Studio playback, MicroProfiler, gameplay readability at range, stacking.

## Known-good example
`Examples/VFX/ice_burst.*` and `Examples/VFX/rain_mobile.*`.

## Recovery
Budget fail: lower tier scale or concurrency. Invisible on bright ground: darken the core color or add a dark outline layer. Luau errors: compare against [[ParticleEmitter - property reference]].

## Related
[[Particle performance rules]], [[00 VFX Index]], [[Capability Index]]
