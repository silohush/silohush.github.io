---
title: Reference - ViewportFrame and 3D item previews
type: reference
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/viewport-frames.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ViewportFrame.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/WorldModel.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [viewportframe, 3d-preview, camera, inventory, icons, brain/ui]
---
# Reference - ViewportFrame and 3D item previews

**Use when:** showing a 3D model inside 2D UI: item icons, pet previews, character portraits, a spinning reward.

## Key facts
- A `ViewportFrame` renders its 3D children through the Camera set in `CurrentCamera`. The camera does not need to be in Workspace; parent it to the frame.
- Defaults (dump): `Ambient (200,200,200)`, `LightColor (140,140,140)`, `LightDirection (-1,-1,-1)`, `ImageColor3` white, `ImageTransparency 0`. There is one directional light; no shadows and no post-processing. The docs note Neon and Glass render at their lowest quality.
- A `Sky` child gives reflective materials a cubemap.
- Parts in a ViewportFrame do not simulate. For animation (Animator on a rig) or raycasts, put the model inside a `WorldModel` child. Physics still does not run.
- The docs advise changing the **camera** to change the view, not the objects: a frame whose children do not change is cached, and moving objects forces re-render work.
- 2D GuiObjects placed inside a ViewportFrame do not render; put labels beside or above it as siblings.
- Objects shown must be clones; a model parented to the frame leaves the Workspace.

## Values (starting values)
| Setting | Value |
|---|---|
| FieldOfView | 30 for icons (less distortion), 50 for a hero preview |
| Camera angle | yaw 30 to 35 degrees, pitch 15 to 20 degrees down |
| Fit | distance = radius / sin(fov / 2) x 1.1 |
| Lighting | Ambient (170,170,170), LightColor (255,250,240), LightDirection (-1,-1.5,-1) |
| Spin | 30 degrees per second, only on the selected or hovered item |
| Live viewports on screen | 12 or fewer on phones; grids use pre-rendered images |

## Code
ModuleScript `ReplicatedStorage/UI/Preview` (client).
```lua
local RunService = game:GetService("RunService")

local Preview = {}

-- Clones the model into the viewport and frames it. Returns a handle with spin/stop/destroy.
function Preview.show(viewport: ViewportFrame, source: Model, fov: number?)
	viewport:ClearAllChildren()

	local world = Instance.new("WorldModel")
	world.Parent = viewport
	local model = source:Clone()
	model:PivotTo(CFrame.new())
	model.Parent = world

	local camera = Instance.new("Camera")
	camera.FieldOfView = fov or 30
	camera.Parent = viewport
	viewport.CurrentCamera = camera

	viewport.Ambient = Color3.fromRGB(170, 170, 170)
	viewport.LightColor = Color3.fromRGB(255, 250, 240)
	viewport.LightDirection = Vector3.new(-1, -1.5, -1)

	local boxCFrame, size = model:GetBoundingBox()
	local centre = boxCFrame.Position
	local radius = size.Magnitude / 2
	local distance = radius / math.sin(math.rad(camera.FieldOfView / 2)) * 1.1

	local yaw, pitch = math.rad(35), math.rad(-18)
	local function place()
		local rotation = CFrame.Angles(0, yaw, 0) * CFrame.Angles(pitch, 0, 0)
		camera.CFrame = CFrame.new(centre) * rotation * CFrame.new(0, 0, distance)
	end
	place()

	local conn: RBXScriptConnection?
	local handle = {}
	function handle.spin(degreesPerSecond: number)
		handle.stop()
		conn = RunService.RenderStepped:Connect(function(dt)
			yaw += math.rad(degreesPerSecond) * dt
			place()
		end)
	end
	function handle.stop()
		if conn then
			conn:Disconnect()
			conn = nil
		end
	end
	function handle.destroy()
		handle.stop()
		viewport:ClearAllChildren()
	end
	return handle
end

return Preview
```
Usage: `local h = Preview.show(panel.ItemView, ReplicatedStorage.Items.Sword); h.spin(30)`; call `h.stop()` when the panel closes.

## Pitfalls
- `GetBoundingBox` on a model with a far-away invisible part gives a huge radius and a tiny item. Strip helper parts from preview clones.
- Scripts inside the clone do not run usefully and particles, beams and trails do not render in a viewport (recall); fake glow with a 2D image behind the frame.
- Dozens of spinning viewports in a grid is a known frame-rate killer. Spin one, keep the rest static, or bake icons to images.
- Each clone costs memory (meshes, textures); destroy on close, especially in recycled lists ([[Recipe - Inventory grid with recycled cells]]).
- `BackgroundTransparency = 1` on the frame keeps the item floating over the card; rarity colour goes on the card, not `ImageColor3` (which tints the whole render).
- Character portraits: clone after `player:HasAppearanceLoaded()` (recall), set the rig's Animator inside the WorldModel, and anchor the root part.
- With `ZIndexBehavior` and CanvasGroup parents a viewport still renders, but each CanvasGroup redraw includes it; do not animate a group that contains a spinning viewport.

## Verify in Studio
Not run. Check framing on tall and wide models, the spin cost with the MicroProfiler on a phone, and which effects (particles, highlights, SurfaceAppearance) actually render.

Related: [[Recipe - Inventory grid with recycled cells]], [[Recipe - Egg hatch and reward reveal screen]], Reference - UI performance (planned), [[Reference - ImageLabel scale types and sprites]]
