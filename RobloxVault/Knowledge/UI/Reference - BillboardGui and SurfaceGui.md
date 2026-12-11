---
title: Reference - BillboardGui and SurfaceGui
type: reference
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/in-experience-containers.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/BillboardGui.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SurfaceGui.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Humanoid.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [billboardgui, surfacegui, nameplate, damage-numbers, world-ui, brain/ui]
---
# Reference - BillboardGui and SurfaceGui

**Use when:** UI must live in the 3D world: nameplates, damage numbers, markers, signs, in-world screens.

## Key facts
**BillboardGui** (always faces the camera; parent to a BasePart or Attachment, or set `Adornee`)
- `Size`: the Scale part is in **studs** (shrinks with distance), the Offset part is in **pixels** (constant on screen). Pick one per axis.
- `StudsOffset` (camera-relative), `StudsOffsetWorldSpace`, `ExtentsOffset`, `ExtentsOffsetWorldSpace`, `SizeOffset` place it. `ExtentsOffsetWorldSpace = (0, 1, 0)` sits on top of the adornee's bounding box whatever its size.
- `MaxDistance` (dump default INF), `AlwaysOnTop` (false), `LightInfluence` (0), `Brightness` (1), `PlayerToHideFrom`, `DistanceStep`, read-only `CurrentDistance`. `DistanceLowerLimit` and `DistanceUpperLimit` are deprecated.

**SurfaceGui** (drawn on one `Face` of a part)
- `SizingMode`: `FixedSize` uses `CanvasSize` (dump default 800 x 600); `PixelsPerStud` uses `PixelsPerStud` (default 50) so text density stays even across parts of any size.
- `AlwaysOnTop`, `LightInfluence`, `Brightness` (0 to 1000; no effect when LightInfluence is 1 or AlwaysOnTop is true), `MaxDistance` (0 means no limit), `ZOffset` to order several guis on one face.
- Children should use Scale sizes, per the docs.

**Input on both:** buttons only work when the gui is under the player's `PlayerGui` (for example placed in StarterGui) with `Adornee` pointing at the part. For SurfaceGui the part needs `CanQuery = true`; for BillboardGui set `Active = true` on the gui and the button.

**Docs versus API dump:** the prose says SurfaceGui `MaxDistance` defaults to 1000 and the class page says `SizingMode` defaults to PixelsPerStud; the dump for `Instance.new` reports 0 and FixedSize. BillboardGui `ClipsDescendants` is true in the docs and false in the dump. Set all three explicitly.

**Default nameplate:** `Humanoid.DisplayDistanceType = None` hides the built-in name and health; `NameDisplayDistance` (default 100) and `HealthDisplayDistance` tune it instead.

## Values (starting values)
| Use | Settings |
|---|---|
| Nameplate | Size `{4,0},{1,0}` (studs), `ExtentsOffsetWorldSpace (0,1.5,0)`, MaxDistance 60, AlwaysOnTop false |
| Damage number | Size `{0,90},{0,36}` (pixels), AlwaysOnTop true, MaxDistance 80, life 0.7 s |
| Objective marker | Size `{0,40},{0,40}`, AlwaysOnTop true, MaxDistance INF, distance label under it |
| Sign or shop board | SurfaceGui PixelsPerStud 50, LightInfluence 0 if it should glow, MaxDistance 150 |

## Code
Client ModuleScript: nameplates and pooled damage numbers.
```lua
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local WorldUi = {}

function WorldUi.nameplate(character: Model, text: string, color: Color3): BillboardGui?
	local head = character:FindFirstChild("Head")
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if not head or not humanoid then return nil end
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None

	local gui = Instance.new("BillboardGui")
	gui.Name = "Nameplate"
	gui.Size = UDim2.fromScale(4, 1)
	gui.ExtentsOffsetWorldSpace = Vector3.new(0, 1.5, 0)
	gui.MaxDistance = 60
	gui.ClipsDescendants = false
	gui.ResetOnSpawn = false
	gui.Adornee = head

	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Text = text
	label.TextColor3 = color
	label.TextScaled = true
	label.FontFace = Font.fromName("Montserrat", Enum.FontWeight.Bold)
	label.AutoLocalize = false -- player names must not be translated
	label.Parent = gui
	local stroke = Instance.new("UIStroke")
	stroke.Thickness = 2
	stroke.Parent = label

	gui.Parent = head
	return gui
end

local pool: { BillboardGui } = {}
local function take(): BillboardGui
	local gui = table.remove(pool)
	if gui then return gui end
	gui = Instance.new("BillboardGui")
	gui.Size = UDim2.fromOffset(90, 36)
	gui.AlwaysOnTop = true
	gui.MaxDistance = 80
	gui.ResetOnSpawn = false
	local label = Instance.new("TextLabel")
	label.Name = "Label"
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.TextSize = 26
	label.FontFace = Font.fromName("Montserrat", Enum.FontWeight.Heavy)
	label.Parent = gui
	local stroke = Instance.new("UIStroke")
	stroke.Name = "Stroke"
	stroke.Thickness = 2
	stroke.Parent = label
	return gui
end

function WorldUi.damage(part: BasePart, amount: number, crit: boolean?)
	local gui = take()
	local label = gui:FindFirstChild("Label") :: TextLabel
	label.Text = tostring(math.floor(amount))
	label.TextColor3 = if crit then Color3.fromRGB(255, 214, 64) else Color3.new(1, 1, 1)
	label.TextSize = if crit then 34 else 26
	label.TextTransparency = 0
	local stroke = label:FindFirstChild("Stroke") :: UIStroke
	stroke.Transparency = 0
	gui.StudsOffsetWorldSpace = Vector3.new((math.random() - 0.5) * 2, 2, 0)
	gui.Adornee = part
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")

	local rise = TweenInfo.new(0.7, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(gui, rise, { StudsOffsetWorldSpace = gui.StudsOffsetWorldSpace + Vector3.new(0, 3, 0) }):Play()
	-- fade in the last 0.25 s (delay 0.45 s); the stroke needs its own tween
	local late = TweenInfo.new(0.25, Enum.EasingStyle.Linear, Enum.EasingDirection.In, 0, false, 0.45)
	local fade = TweenService:Create(label, late, { TextTransparency = 1 })
	TweenService:Create(stroke, late, { Transparency = 1 }):Play()
	fade:Play()
	fade.Completed:Once(function()
		gui.Adornee = nil
		gui.Parent = nil
		table.insert(pool, gui)
	end)
end

return WorldUi
```

## Pitfalls
- Damage numbers are created on each **client** from a remote or attribute change; server-created billboards replicate to everyone and cost bandwidth.
- Hundreds of live BillboardGuis are expensive; pool them, cap concurrent numbers (about 20), merge rapid hits.
- `AlwaysOnTop` nameplates show through walls and reveal hidden players.
- Scale-sized billboards become unreadable far away and huge up close; pixel-sized ones clutter at distance. Use `MaxDistance` either way.
- A UIStroke on a fading label stays visible unless its `Transparency` is tweened as well (done above).
- Player-typed text on a sign must be filtered and must not become a chat channel; see [[Reference - Text labels fonts and rich text]].

## Verify in Studio
Not run. Check the three defaults that disagree between docs and dump, and whether the stroke fade is needed or follows TextTransparency.

Related: [[Reference - Text labels fonts and rich text]], Reference - UI performance (planned), [[Reference - ScreenGui properties and safe-area insets]], Guide - UI accessibility and localisation (planned)
