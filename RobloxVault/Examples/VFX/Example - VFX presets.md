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

## Pet halo (batch 4 gap closed on paper)
`pet_halo.preset.json`: looping halo budgeted for 12, 20 and 30 pets at low, mid and high tier (worst case 100, 394 and 717 live particles; see `pet_halo.evidence.json`). `pet_halo.luau` builds the emitters; `pet_halo_orbit.luau` moves three attachments per pet in a circle on the client. Neither script has been run in Studio. Style: [[Style - Voxel stud creatures]].
