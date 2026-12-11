---
title: Reference - SurfaceAppearance PBR maps and texture limits
type: reference
region: blender
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SurfaceAppearance.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/AlphaMode.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/surface-appearance.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/modeling/texture-specifications.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/parts/textures-decals.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/improve.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AssetService.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [surfaceappearance, pbr, texture, memory, limits, brain/blender]
---
# Reference - SurfaceAppearance PBR maps and texture limits

**Use when:** authoring or sizing textures for a MeshPart, or deciding between `TextureID` and a `SurfaceAppearance`.

## Key facts
A `SurfaceAppearance` is a child of a MeshPart and overrides `MeshPart.TextureID`. The PBR guide lists **five** map types: colour, normal, roughness, metalness, emissive.

| Property (ContentId / Content) | Content of the image |
|---|---|
| `ColorMap` / `ColorMapContent` | Albedo, RGB 24-bit; alpha used per `AlphaMode` |
| `NormalMap` / `NormalMapContent` | Tangent space, OpenGL format (G not inverted), RGB 24-bit. Flat = (127,127,255). No world or object space. The mesh needs tangents. |
| `RoughnessMap` / `RoughnessMapContent` | 8-bit greyscale; black smooth, white rough |
| `MetalnessMap` / `MetalnessMapContent` | 8-bit greyscale; black non-metal, white metal. No effect when `Lighting.EnvironmentSpecularScale` is 0. |
| `EmissiveMaskContent` | 8-bit greyscale mask; with `EmissiveStrength` (float, default 1) and `EmissiveTint` (Color3, default white). Marketplace items: strength 0 to 40. |

Other properties: `AlphaMode` (`Enum.AlphaMode`, default **Overlay**), `Color` (Color3 tint, default white, multiplies the colour map, free at runtime), `ResampleMode` (`Enum.ResamplerMode` Default or Pixelated).

AlphaMode:
- **Overlay**: transparent texels show the MeshPart's own `Color`.
- **Transparency**: alpha cuts the surface. With `MeshPart.Transparency = 0` opaque texels render fully opaque with proper depth (foliage, lace). With Transparency at least 0.02 a blended mode is used for soft gradients, with weaker occlusion and effects support.
- **TintMask**: alpha controls how strongly `Color` tints. Keep colour data in transparent texels (no premultiplied alpha).
- **Opaque**: ignores alpha (the enum item is tagged NotBrowsable).

Scripting: every map property is **PluginSecurity** for writing (the ContentId forms also for reading). Game scripts cannot assign maps on an existing instance. At runtime use `AssetService:CreateSurfaceAppearanceAsync({ColorMap = content, NormalMap = ..., RoughnessMap = ..., MetalnessMap = ..., EmissiveMask = ...})`; maps cannot be swapped afterwards. `Color`, `AlphaMode`, `EmissiveStrength`, `EmissiveTint` are writable.

## Values
**Maximum texture size: what the docs say.** The texture specification page contradicts itself:
- "Resolution" bullet: Roblox supports up to **4096 x 4096**; the engine loads low quality first and ramps up by device.
- "UV mapping" section, same page: supports up to **1024 x 1024** for texture maps.
- PBR budget table: 1024 x 1024 is labelled "(maximum)" as the recommended budget for an 8 x 8 x 8 stud asset.
- Avatar and accessory pages: Marketplace textures cannot exceed **2048 x 2048**; larger ones are downscaled.
- `EditableImage.Size`: maximum 1024 x 1024 (hard limit for that class only).

Working rule for this vault: author at 1024 or below; 2048 only for a hero asset that fills the screen; never assume 4096 survives on phones. Record the actual result when first tested.

Recommended sizes from the docs:
| Asset size (studs) | Basic texture | PBR maps |
|---|---|---|
| 1x1x1 | | 64 to 128 |
| 2x2x2 | | 256 |
| 4x4x4 / 5x5 | 256 | 512 |
| 8x8x8 / 10x10 | 512 | 1024 |
| 20x20 | 1024 | 1024 |

Memory: GPU cost depends on pixel count, not file size; 1024 uses four times the memory of 512. Uploads are transcoded to a fixed format, so palette PNGs, JPEG compression or dropping alpha save nothing in memory. Make every map the same size as the colour map. One tinted greyscale colour map replaces several coloured ones. Pixelated textures are stored uncompressed and never stream at lower resolution, so keep them tiny.

## Pitfalls
- DirectX normal maps (green down) make bumps look like dents: flip G.
- Setting `TextureID` does nothing visible while a SurfaceAppearance with a colour map exists.
- An atlas forces the whole atlas to stream at the highest resolution any user of it needs; share an atlas only between parts that batch together.
- An `EditableImage` assigned to a SurfaceAppearance map on the server shows a checkerboard on clients (EditableImages do not replicate).

## Verify in Studio
Unrun. Upload one 4096, one 2048 and one 1024 colour map of a test grid, apply each, and record in this note what resolution is actually displayed on desktop and on a phone.

Related: [[Roblox mesh, rig and texture limits - reference]], [[Guide - Baking AO and normal maps in Blender]], Reference - Triangle and texture budgets by asset class (planned)
