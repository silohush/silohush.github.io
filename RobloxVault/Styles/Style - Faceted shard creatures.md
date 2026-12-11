---
region: 3d
evidence: docs-read
title: Style - Faceted shard creatures
type: style
domain: modeling
tags: [creatures, pets, bosses, low-poly, shard, turnaround, blender, brain/parietal]
difficulty: intermediate
roblox_verified: 2026-12
tested_in_studio: false
sources: [user reference sheets batch 3]
related: [[Intake log - batch 3]], [[Roblox mesh, rig and texture limits - reference]]
---

# Style: faceted shard creatures

Observed from 19 user turnaround sheets. Values marked (mine) are untested starting points.

## Use when
Making pets, bosses or mounts in the layered low-poly look: a body built from overlapping tapered shards, with glowing eyes and accents.

## Result
A readable silhouette from three views (front, side, three-quarter) and a creature that fits a themed roster.

## Rules read from the references
1. **Silhouette first.** Each creature has one anchor shape: antlers, horns, crest, wings, crown of crystals or tusks. Block that in before any detail.
2. **Shard layering.** Fur, scales, feathers and plates are tapered triangular shards overlapping like roof tiles, larger on the back and shoulders, smaller toward the face and paws.
3. **Three colour families.** Neutral body, one accent hue, one glow hue. Examples: ice wolf (grey-blue, ice blue, cyan), fire dragon (charcoal, orange, red), moss golem (stone grey, moss green, amber).
4. **Emissive only where it means something.** Eyes, runes, cracks, crystal tips, claw tips. The body stays matte.
5. **Element themes** reused across the roster: ice, fire, nature or stone, arcane or shadow, night, light.
6. **Extras that sell the theme:** floating droplets, embers, wisps or stars around the body (ghost stag, phoenix, night dragon).
7. **Stylised, not realistic proportions:** oversized head, horns or tusks; short thick legs on heavy beasts.

## Review harness
Render the same creature in three views on a dark navy ground (front, side, three-quarter right) with the name label, and check the silhouette in each. Reject if the silhouette is unclear at thumbnail size.

## Build outline in Blender (mine, untested)
1. Block out the body with a low-poly base and a mirror modifier.
2. Add the anchor feature as separate objects.
3. Place shards as cones or flattened pyramids, either by hand or with geometry nodes (distribute points on faces, instance, align to normal). The Blender manual pages for these nodes could not be fetched in this session: **(open)**.
4. Assign materials: matte body, accent, emissive.
5. Check triangle count against [[Roblox mesh, rig and texture limits - reference]]. Shards add up fast; merge or delete small ones.
6. Export per the FBX settings in [[Pipeline - Blender to Roblox animation]].

## Pitfalls
- Shard counts blow the 20,000 triangle limit quickly.
- One material per mesh: split emissive parts into separate meshes, or use an emissive map.
- Emissive in Roblox needs Neon material or an emissive map; glow strength depends on Bloom, see [[Glow tools - Bloom Highlight and friends]].

## Check
Silhouette readable in all three views, three colour families only, glow limited to the intended parts, under triangle limit.
