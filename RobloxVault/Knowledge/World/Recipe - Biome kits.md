---
title: Recipe - Biome kits
type: recipe
region: world
status: assumption
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/Material.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Atmosphere.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Lighting.yaml]
tags: [biome, palette, props, theme, kit, brain/world]
---
# Recipe - Biome kits

**Use when:** a generator or builder needs a ready theme: palette, prop list, materials, lighting direction and one signature landmark per biome.

## Key facts
- Palettes are design choices (starting value), written in the same roles `Tools/runway_map.py` uses: `ground` (lane or main floor), `groundB` (second floor tone), `accent` (edge strips, glow, interactives), `wall`, `cap` (tops, highlights), `fog` (also sky tint).
- The Snow row is the generator's `frost` theme unchanged. Lava is `ember` with a lighter side floor. Pine here is a greener variant (the generator's `pine` keeps the frost blues). The other six have no generator entry yet.
- Every row except Snow passes the three contrast rules in [[Guide - Colour and value planning for maps]] (computed, not viewed). Snow fails lane against accent (ratio 1.29): its edge strip needs glow or a dark border.
- Material names are real `Enum.Material` items. Use at most 3 per kit.
- Lighting pointers use `Lighting.ClockTime`, `Lighting.Ambient`/`OutdoorAmbient`, fog (`FogStart`/`FogEnd`/`FogColor`) or an `Atmosphere` (`Density`, `Haze`, `Color`). Values are directions, not tested presets.
- A theme changes colours and prop kinds, never the layout rules.

## Values
| Biome | ground | groundB | accent | wall | cap | fog |
|---|---|---|---|---|---|---|
| Snow (frost) | #e9f1fb | #3f5fae | #63e6ff | #3a57a8 | #f2f7ff | #7fa3e6 |
| Pine forest | #dfe9e2 | #3d6b4a | #d9730d | #22382c | #f2f7ff | #9fc3b0 |
| Lava (ember) | #2a2424 | #66423a | #ff8a3d | #2c1f1f | #6b3a2a | #c05a3a |
| Desert | #f1dba6 | #b98549 | #0b7f8a | #33200f | #f6e3b4 | #f0d9a8 |
| Jungle | #5f8f3a | #2f5d2a | #ffd23f | #3b3a22 | #9bd35a | #7fb98a |
| Candy | #fff0f6 | #ff8fc2 | #1f9fc4 | #4a2a1c | #fff5fb | #ffe3f1 |
| Crystal cave | #2b2540 | #4d4078 | #b388ff | #1d1830 | #7ff3ff | #3b2f66 |
| City | #70767f | #3f454e | #ffd447 | #2b3038 | #cfd6df | #aab7c8 |
| Underwater | #3a93a3 | #1b5568 | #ffe66d | #123f4f | #9be7e0 | #1e6f8a |

| Biome | Prop kinds (6 to 8) | Materials | Lighting pointer | Signature landmark |
|---|---|---|---|---|
| Snow | ice spire, dead tree, snow rock, crystal, snow mound, frozen lamp, ice arch piece | SmoothPlastic, Ice, Neon | cold ambient, low sun (ClockTime 8 or 16), fog from 150 studs, low bloom | rune pillar 30 tall with accent glow |
| Pine forest | pine (3 sizes), boulder, log, stump, brazier, fern clump, fence | SmoothPlastic, Wood, Grass | warm point lights against cool ground, ClockTime 17, light haze | watchtower 34 tall with fire |
| Lava | ember spire, ash tree, basalt column, lava crack (flat Neon), brazier, bone pile, chain post | Basalt, CrackedLava, Neon | dark ambient, orange fog, glow from below, strong bloom on accent only | volcano vent or obsidian gate 40 tall |
| Desert | cactus (2 kinds), sandstone rock, dune mound, dry bush, pot cluster, palm, ruin column | Sand, Sandstone, SmoothPlastic | high sun (ClockTime 13), warm ambient, far fog 400+ | pyramid or broken colossus 50 tall |
| Jungle | broad tree, vine arch, giant leaf plant, mossy rock, totem, mushroom, fallen trunk | Grass, LeafyGrass, Wood | green-tinted ambient, shafts through gaps, medium haze | temple head or giant tree 60 tall |
| Candy | lollipop tree, candy cane, gumdrop, cupcake rock, sprinkle patch, chocolate bar wall, donut ring | SmoothPlastic, Plastic, Neon | bright even light (ClockTime 12), pink-white fog, no hard shadows | cake tower 45 tall |
| Crystal cave | crystal cluster (3 sizes), stalagmite, stalactite, glow mushroom, ore vein, rubble | Slate, Glass, Neon | near-black ambient, light only from accent crystals (PointLights), short fog 120 | giant crystal 35 tall, the brightest object |
| City | street lamp, bench, car block, bin, sign, traffic cone, planter, kiosk | Concrete, Metal, Glass | neutral daylight or night with lit windows, haze at 300 | clock tower or billboard tower 70 tall |
| Underwater | coral fan, kelp (tall strips), rock arch, shell, bubble vent, anchor, wreck rib | Sand, Slate, Neon | blue-green fog from 60 to 250, dim top light, slow moving caustic decal optional | shipwreck or giant clam with light |

Per-kit rules (starting value):
- One landmark kind, reserved for landmarks only (minimum spacing 60 to 120 studs).
- 2 tall kinds (14 studs or more), 2 or 3 medium (5 to 10), 2 low (under 4, no collision).
- Prop weights: the most common kind 25 to 45% of placements, landmark kind 4 to 10%.
- `accent` covers under 10% of visible area; warm accent on cool palettes and the reverse.
- `fog` equals the sky colour so the skyline fades instead of cutting.

## Code
```lua
-- ModuleScript in ReplicatedStorage: theme lookup for builders
local function hex(h: string): Color3
	return Color3.fromHex(h)
end
return {
	desert = {
		ground = hex("#f1dba6"), groundB = hex("#b98549"), accent = hex("#0b7f8a"),
		wall = hex("#33200f"), cap = hex("#f6e3b4"), fog = hex("#f0d9a8"),
		groundMaterial = Enum.Material.Sand, propMaterial = Enum.Material.SmoothPlastic,
		props = { cactus = 0.3, sandstone_rock = 0.25, dune_mound = 0.15, dry_bush = 0.15, pot_cluster = 0.08, ruin_column = 0.07 },
		landmark = "ruin_column",
	},
}
```

## Pitfalls
- Dark palettes (lava, crystal, underwater) hide gameplay parts. Lane and interactives must stay the lightest or most saturated things on screen.
- `Glass` and other transparent props stacked behind each other cost overdraw; keep transparent kinds under 10% of props.
- `Neon` looks different with and without bloom and at low graphics levels; never rely on it alone to mark danger.
- Underwater built with terrain water makes characters swim; build it dry with fog and floating particles unless swimming is wanted.

## Verify in Studio
None of these kits has been built. For each kit used, screenshot at phone resolution, check lane contrast in greyscale, and adjust fog so the landmark is readable at 150 studs.

Related: [[Guide - Colour and value planning for maps]], [[Reference - Materials MaterialVariant and part colour]], [[Recipe - Lane and runway maps]], [[Style - Voxel snow biome]]
