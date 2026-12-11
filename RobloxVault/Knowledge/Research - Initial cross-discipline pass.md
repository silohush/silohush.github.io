---
title: Research - Initial cross-discipline pass
type: research
region: process
status: draft
verified: 2026-12-11
tags: [research, priorities, brain/temporal]
---
# Research - Initial cross-discipline pass

What each discipline usually delivers, the engine constraints that matter, what the vault can do now, and what is missing. Priority = how many other workflows the gap blocks. Source basis: the Roblox pages in [[Sources]] plus the user reference batches. Items marked (recall) are from general knowledge and need a doc check before they become procedures.

| Discipline | Common deliverables | Constraints to respect | Have now | Missing (priority) |
|---|---|---|---|---|
| Roblox and Luau | systems, modules, remotes, saves | client/server split, DataStore budgets (recall), `task` scheduler | tested logic modules ([[Workflow - Gameplay logic tests]]) | Roblox adapters, Luau typecheck, playtest harness (**P1**) |
| 3D and Blender | props, kits, creatures, accessories | 20,000 tris, 4 influences, one material, UV 0-1 ([[Roblox mesh, rig and texture limits - reference]]) | procedural mesh and audit | real Blender run, import test, texture bake (**P1**) |
| Rigging and animation | locomotion, combat, emotes | Animator, priorities, markers ([[AnimationTrack and Animator - reference]]) | playback checks on JSON | Blender-to-Roblox import path, KeyframeSequence export (**P1**) |
| Game art and style | profiles per family | silhouette at gameplay distance | [[Style - Faceted shard creatures]], [[Style - Voxel snow biome]], [[Style - Dark fantasy shop UI]] | texture strategy per style (P2) |
| UI and UX | HUDs, shops, inventories | safe area, touch, gamepad focus | wireframe checker | Luau generation from spec, Studio screenshots (**P1**) |
| Audio | UI, Foley, loops | clipping, loudness, loops | synth and checks | listening review, Studio playback (P2) |
| VFX | abilities, weather | emitter limits and mobile rates ([[Particle performance rules]]) | validator and generator | profiling, beams and trails presets (P2) |
| World design | blockouts, biomes | scale, streaming (recall) | grid blockouts | terrain generation, kits, lighting (P2) |
| Accessibility | contrast, input, motion | WCAG ratios, input methods | contrast and focus checks | text scaling and motion reduction patterns (P3) |
| Performance and testing | budgets, profiling | MicroProfiler, mobile | budget arithmetic | live profiling (**P1**, needs Studio) |
| Live operations | events, analytics | data schemas, moderation | none | all (P3) |

## Blockers shared by many workflows
1. **No Studio connection verified.** Blocks every "imported" and "playtested" claim.
2. **No Blender here.** Blocks `.blend` source, renders, rig and animation import.
3. **No Luau runtime.** Luau-only syntax and typing are unchecked.
4. **Docs host refusals.** Blender manual returned 403.

## Next research, in order
1. Studio MCP probe and import test of the two example `.glb` files.
2. Blender install check and the FBX export script on a skinned mesh.
3. Real Roblox animation round trip, then replace the synthetic clips.
4. Luau analyzer on the generated `.luau` files.
