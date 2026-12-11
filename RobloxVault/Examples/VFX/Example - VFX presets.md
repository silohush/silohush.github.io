---
title: Example - VFX presets
type: example
region: vfx
status: checked off-engine
verified: 2026-12-11
tags: [brain/occipital]
---
# Example - VFX presets

Produced by [[Workflow - VFX preset check]].

| Preset | Worst-case live particles (low / mid / high) | Core contrast vs worst background |
|---|---|---|
| `ice_burst` | 55 / 209 / 448 | 1.98 |
| `rain_mobile` | 90 / 248 / 496 | 1.98 |

Both first failed visibility on a pale snow background (ratio 1.13) and were repaired by darkening the core colors. The generated `.luau` modules were not run.
