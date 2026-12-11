---
region: 3d
evidence: docs-read
title: Roblox mesh, rig and texture limits - reference
type: reference
domain: modeling
tags: [mesh, triangles, skinning, texture, surfaceappearance, limits, export, brain/parietal]
difficulty: beginner
roblox_verified: 2026-12
tested_in_studio: false
sources: [create.roblox.com/docs/art/modeling/specifications, texture-specifications, surface-appearance, export-requirements, avatar/character-bodies/specifications, parts/meshes]
related: [[Style - Faceted shard creatures]], [[Pipeline - Blender to Roblox animation]]
---

# Roblox mesh, rig and texture limits

## Use when
Before modelling, optimising or exporting any mesh, creature, prop or character part. Check every number here against the model before upload.

## Geometry (general specifications)
- Triangles per mesh: **20,000 maximum**.
- Geometry must be watertight: no exposed holes, no visible backfaces. Thickness cannot be 0.
- Quads where possible (guidance, not a hard limit).
- Not stated: vertices per mesh, maximum size in studs, file size.

## Rigging and skinning
- Max **4 bone or joint influences per vertex**.
- Bones and joints frozen: scale 1,1,1 and rotation 0,0,0. Root joint at 0,0,0 and with no influences.
- Only one animation track can be exported with a mesh or model.
- Not stated for general meshes: bone count.
- Avatar R15 body: 15 separate meshes. Advanced R15 allows up to 37 extra optional bones.

## Avatar body triangle budgets
Head 4,000. Torso 1,750. Each arm and each leg 1,248. Total 10,742. The page says doubling quads estimates triangles.

## Textures
- Formats for separate uploads: png, jpg, tga, bmp.
- One material per mesh object. One UV set only, all UVs inside 0 to 1 space, overlap allowed.
- Resolution: the page says up to 4096 x 4096, and in the UV section says 1024 x 1024. **The two figures conflict. Treat 1024 as the safe value and test 2048 or higher.**
- Size guidance: 5x5 stud object 256, 10x10 stud 512, 20x20 stud 1024.
- Marketplace avatar assets: textures no larger than 2048 x 2048, Material Plastic, Transparency 0.

## SurfaceAppearance (PBR) maps
- Map types: color, normal, roughness, metalness, emissive. (The Meshes page says "four"; the PBR page lists five and is the more specific source.)
- Normal maps: OpenGL format, tangent space only.
- Roughness, metalness and emissive are single-channel 8-bit grayscale. Color and normal are RGB 24-bit.
- Make all maps the same size as the color map.
- Budget by object size: 256 per 2x2x2 studs, 512 per 4x4x4, 1024 at 8x8x8 and larger. Rigid accessory non-color maps: 256 maximum.
- Emissive strength for Marketplace items: 0 to 40.

## Export (FBX)
Format .fbx. Blender: FBX Unit Scale on, Add Leaf Bones off. Maya: Up Axis Y. Other settings: [[Pipeline - Blender to Roblox animation]].

## Pitfalls
- Official pages disagree on max texture size and PBR map count. Test in Studio and record the result here.
- Creature budgets for pets or bosses are not published; plan under 20,000 triangles and measure.
- Rigid and layered accessory limits, dynamic heads and the rigging page were not read: **(open)**.

## Check
Triangle count under 20,000, every vertex has at most 4 influences, transforms frozen, one material, UVs inside 0-1, maps equal size.
