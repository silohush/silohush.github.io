---
title: Reference - Materials MaterialVariant and part colour
type: reference
region: world
status: docs-read
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/Material.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/MaterialService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/MaterialVariant.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/MaterialPattern.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/parts/materials.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/Color3.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/design.md]
tags: [materials, materialvariant, colour, parts, style, brain/world]
---
# Reference - Materials MaterialVariant and part colour

**Use when:** choosing `Enum.Material` values and colours for generated Parts, or adding a custom material.

## Key facts
`Enum.Material` items (docs):
- Parts only: `Plastic`, `SmoothPlastic`, `Neon`, `Wood`, `Marble`, `Granite`, `Pebble`, `CorrodedMetal`, `DiamondPlate`, `Foil`, `Metal`, `Fabric`, `Glass`, `ForceField`, `Cardboard`, `Carpet`, `CeramicTiles`, `ClayRoofTiles`, `RoofShingles`, `Leather`, `Plaster`, `Rubber`.
- Parts and Terrain: `WoodPlanks`, `Basalt`, `Slate`, `CrackedLava`, `Concrete`, `Limestone`, `Pavement`, `Brick`, `Cobblestone`, `Rock`, `Sandstone`, `Grass`, `LeafyGrass`, `Sand`, `Snow`, `Mud`, `Ground`, `Asphalt`, `Salt`, `Ice`, `Glacier`.
- Terrain only: `Air`, `Water`.
- `Glass` refraction is not supported on mobile. `ForceField` needs a MeshPart with a texture and UVs.

`MaterialVariant` (lives under `MaterialService`):
- `BaseMaterial` (write is plugin-only), `StudsPerTile` (default 10; larger = bigger texture), `MaterialPattern` (`Regular` for man-made tiling, `Organic` for less repetition), `CustomPhysicalProperties`, emissive: `EmissiveStrength`, `EmissiveTint`.
- `ColorMap`, `NormalMap`, `RoughnessMap`, `MetalnessMap` are plugin-security: set them in Studio's Material Manager, not from game scripts.
- Apply per part: `part.Material = base` and `part.MaterialVariant = "Name"`.
- Override a base material everywhere (parts and terrain): `MaterialService:SetBaseMaterialOverride(material, name)`; read with `GetBaseMaterialOverride`, look up with `GetMaterialVariant(material, name)`.
- Built-in materials use far less memory than custom textures (docs). Naming convention from the docs: base first, e.g. `GrassWet`, `GrassDry`.

Colour: `Color3.fromRGB(r, g, b)` (0 to 255), `Color3.fromHex("#63e6ff")`, `Color3.fromHSV(h, s, v)` (0 to 1), `c:Lerp(other, alpha)`, `c:ToHex()`, `c:ToHSV()`. Set `BasePart.Color`; `BrickColor` is a fixed palette and only still needed for `Team.TeamColor` and `SpawnLocation.TeamColor`.

## Values
Stylised reads (starting value, judgement):
| Look | Use | Avoid |
|---|---|---|
| Flat cartoon, voxel, simulator | `SmoothPlastic` for nearly everything, colour carries the theme | `Plastic` (visible grain), realistic stone |
| Glow lines, crystals, lava cracks | `Neon`, small area, bright saturated colour | Neon on large floors (blows out with bloom) |
| Ice, glass accents | `Glass` at Transparency 0.3 to 0.6, or `Ice` opaque | stacked transparent layers |
| Soft organic ground | `Sand`, `Snow`, `Grass` with a custom colour | `Slate`, `Cobblestone` at small scale (noisy) |
| Metal trim | `Metal` or `DiamondPlate` with low saturation | `Foil` |

Rule: at most 3 materials per kit, one of them dominant at 70% or more of visible area.

## Code
```lua
-- Script in ServerScriptService: theme table to parts
local THEME = {
	ground = { Color3.fromHex("#e9f1fb"), Enum.Material.SmoothPlastic },
	edge = { Color3.fromHex("#63e6ff"), Enum.Material.Neon },
	rock = { Color3.fromHex("#c7d6ee"), Enum.Material.Slate },
}
local function paint(part: BasePart, role: string, shade: number?)
	local entry = THEME[role]
	local base: Color3 = entry[1]
	-- shade in -1..1 darkens or lightens for variation between copies
	local target = if (shade or 0) < 0 then Color3.new(0, 0, 0) else Color3.new(1, 1, 1)
	part.Color = base:Lerp(target, math.abs(shade or 0) * 0.15)
	part.Material = entry[2]
end
return paint
```

## Pitfalls
- A MaterialVariant name that does not exist for the part's base material silently falls back to the base look.
- An override changes every part and terrain cell of that base material; use per-part `MaterialVariant` when only some surfaces should change.
- Neon ignores lighting, so it cannot show form; never build a whole prop from it.
- Part colour multiplies the material texture: dark colours on textured materials turn to mud. Keep value above 25% for textured materials.
- `Color3.new` takes 0 to 1; passing 255 gives white.

## Verify in Studio
Not run. Check each chosen material at the lowest graphics level on a phone, and that hex colours match the palette after lighting is applied.

Related: [[Guide - Colour and value planning for maps]], [[Recipe - Biome kits]], [[Reference - Part properties for building]], [[Glow tools - Bloom Highlight and friends]]
