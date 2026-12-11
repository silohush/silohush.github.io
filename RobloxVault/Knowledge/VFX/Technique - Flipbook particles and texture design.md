---
title: Technique - Flipbook particles and texture design
type: technique
region: vfx
status: docs-read
verified: 2026-12-11
sources: ["Tools/data/roblox_api.json (Studio 0.750 API dump)", https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/effects/particle-emitters.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ParticleEmitter.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/improve.md]
tags: [vfx, flipbook, texture, particles, authoring, brain/vfx]
---
# Technique - Flipbook particles and texture design

**Use when:** authoring particle textures (dot, spark, ring, smoke, shard) or an animated sprite sheet, and wiring the flipbook properties.

## Key facts
Flipbook properties (defaults from the API dump):

| Property | Default | Notes |
|---|---|---|
| `FlipbookLayout` | None | None, Grid2x2 (4 frames), Grid4x4 (16), Grid8x8 (64), Custom |
| `FlipbookSizeX` / `FlipbookSizeY` | 1 / 1 | columns / rows, only with Custom |
| `FlipbookMode` | Loop | Loop, OneShot, PingPong, Random |
| `FlipbookFramerate` | 1 to 1 | NumberRange, maximum 30 fps; ignored by OneShot |
| `FlipbookStartRandom` | false | each particle starts on a random frame |
| `FlipbookBlendFrames` | true | linear crossfade between frames instead of a hard swap |
| `FlipbookIncompatible` | error text | read it to see why a sheet was rejected |

- OneShot plays the sheet exactly once across each particle's Lifetime: effective frame rate = frames / Lifetime. Use it for explosions and puffs.
- Random mode crossfades between random frames; good for twinkles at low frame rates.
- `FlipbookStartRandom = true` with `FlipbookFramerate = 0` gives each particle one random static frame: cheap variety (leaf shapes, rock chips).
- Sheet size: the property text says the texture size must be an exact multiple of the layout size; the default error string in the dump says the texture must be 1024 by 1024. The docs example is 1024 x 1024 at 8x8. Author sheets square at 1024 to satisfy both.
- Leave transparent spacing around every frame; mip filtering may need more (docs). Frame order: left to right, top to bottom (recall).
- Clients low on memory switch flipbooks off (docs). Fewer unique sheets, smaller sheets and reused textures cost less memory. A 1024 texture uses four times the graphics memory of a 512.
- The 0.750 dump also lists `AlphaErosion`, `Warp*` and `Detail*` emitter properties. They are not described on the docs pages read; not covered here.

## Texture design rules
- PNG with a transparent background (docs). White RGB everywhere and the shape in alpha, so `Color` can tint it to anything. Keep the RGB of fully transparent pixels white too, or filtering drags a dark fringe into the edge (general texture practice; Roblox's own handling not checked).
- Greyscale art without alpha only works with `LightEmission = 1`, which hides the dark regions (docs).
- A particle is always a square quad. Author square images; get streak proportions with `Squash`, not a wide image.
- Pad 2 to 4 px of empty border so the edge never touches the quad boundary.
- Starting set, reused across every recipe (reuse lowers memory and draw calls):

| Texture | Size | Design |
|---|---|---|
| soft dot | 128 | radial falloff to zero at 90% radius, no hard core |
| spark streak | 128 | horizontal sliver, bright centre, pointed ends; pairs with VelocityParallel |
| thin ring | 512 | ring touching the padding, 4% stroke, soft outer falloff, sharper inner edge |
| smoke puff | 512 | three or four overlapping soft lobes, uneven alpha inside, no straight edges |
| shard | 256 | angular sliver pointing right, hard alpha edge, light bevel on one side |
| 4-point star | 128 | thin cross flare with a small soft centre |
| fire sheet | 1024, 4x4 | one puff rolling and breaking up, brightness falling over the 16 frames |

## Code
Wiring a flipbook with a static fallback (client):

```lua
local function applyFlipbook(e: ParticleEmitter, sheet: string, fallback: string,
	layout: Enum.ParticleFlipbookLayout, mode: Enum.ParticleFlipbookMode, fps: number?)
	e.Texture = sheet
	e.FlipbookLayout = layout
	e.FlipbookMode = mode
	e.FlipbookBlendFrames = true
	if mode ~= Enum.ParticleFlipbookMode.OneShot then
		e.FlipbookFramerate = NumberRange.new(math.min(fps or 12, 30))
	end
	task.delay(1, function() -- give the texture time to load before checking
		if e.Parent and e.FlipbookIncompatible ~= "" then
			warn("Flipbook rejected:", e.FlipbookIncompatible)
			e.FlipbookLayout = Enum.ParticleFlipbookLayout.None
			e.Texture = fallback
		end
	end)
end
```

Packing frames into a padded sheet (Python with Pillow, run outside Roblox):

```python
from PIL import Image
def pack(frames, grid=4, sheet=1024, pad=8):
    cell = sheet // grid
    out = Image.new("RGBA", (sheet, sheet), (255, 255, 255, 0))
    for i, path in enumerate(frames[: grid * grid]):
        f = Image.open(path).convert("RGBA").resize((cell - 2 * pad, cell - 2 * pad), Image.LANCZOS)
        out.paste(f, ((i % grid) * cell + pad, (i // grid) * cell + pad))
    return out
```

## Pitfalls
- A sheet that fails the layout check silently renders as one image containing every frame. Always read `FlipbookIncompatible` once during development.
- Loop mode at a fixed frame rate makes every particle animate in step. Set `FlipbookStartRandom = true` or a framerate range such as 10 to 14.
- 64-frame sheets at 1024 leave 128 px per frame; that is soft for large fireballs. Prefer 4x4 with blending.
- Bright RGB baked into the texture cannot be tinted darker cleanly; keep textures white and put colour in `Color`.
- Whether `FlipbookIncompatible` is empty for a valid sheet, and when it updates, is not stated in the docs. Verify before relying on the fallback code.

## Verify in Studio
Not run. Import one 4x4 sheet, confirm frame order and that OneShot ends on the last frame at particle death, compare blending on and off, and check edges for dark fringes against a bright sky.

Related: [[ParticleEmitter - property reference]], [[Recipe - Explosion]], [[Pattern - VfxKit emitter spec builder]], [[Roblox mesh, rig and texture limits - reference]], [[Particle performance rules]]
