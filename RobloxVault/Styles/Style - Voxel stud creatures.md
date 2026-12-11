---
title: Style - Voxel stud creatures
type: style
region: styles
status: implemented
verified: 2026-12-11
tags: [style, voxel, pets, brain/occipital]
---
# Style - Voxel stud creatures

Decoded from the turntable clips in [[Intake log - batch 4]]. Built by [[Workflow - Voxel forge]].

- **Body from big simple volumes:** ellipsoids for torso, capsules for legs and neck, a sweep for horns and tails. Around 40 to 60 voxels long.
- **Proportions:** thick legs, big head, one oversized feature (horns, antlers, crown, shell).
- **Colour:** body family in two close tones speckled together (about 30 percent), one dark family for legs and face, one metal or accent, one glow. Ten palette entries at most.
- **Caps:** a lighter colour on upward faces (snow, moss, ash) at 50 to 75 percent coverage.
- **Glow:** eyes, hoof bands, back crystals, antler tips. Neon material or an emissive mesh, plus Bloom ([[Glow tools - Bloom Highlight and friends]]).
- **Straps and markings** are painted onto existing voxels (`op: recolor`), never added as slabs.
- **Story prop:** the best references carry a tiny scene (village, tree, rider). Model it as separate parts on the back.
- **Ambient effects in game:** orbiting sparkles and a ground ring ([[Technique - Character aura]]).
- **Budget:** the frost ram is 7,572 triangles as one mesh; as Parts it would be about 4,300, so pets must be meshes.

Example: `Examples/Voxel/frost_ram/`.
