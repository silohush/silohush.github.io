---
title: Recipe - Loading screen and title menu
type: recipe
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/players/loading-screens.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ReplicatedFirst.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ContentProvider.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/AssetFetchStatus.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [loading-screen, replicatedfirst, preload, main-menu, title, brain/ui]
---
# Recipe - Loading screen and title menu

**Use when:** replacing the default Roblox loading screen and showing a title menu before play.

## Key facts
- Contents of `ReplicatedFirst` reach the client before anything else, so the loading ScreenGui and its LocalScript live there. Keep the folder small: everything in it delays the first frame.
- `ReplicatedFirst:RemoveDefaultLoadingScreen()` removes the Roblox screen at once. Call it after your own gui is parented to PlayerGui.
- `game:IsLoaded()` and `game.Loaded` tell when the initial instances have replicated. Assets (images, meshes, sounds) can still be downloading.
- `ContentProvider:PreloadAsync(list, callback)` yields until the listed instances or asset strings are fetched; the callback receives the content id and an `Enum.AssetFetchStatus`. The docs say `RequestQueueSize` should not drive a progress bar; count finished items instead.
- The docs list SurfaceAppearance and MaterialVariant content as not preloadable this way.
- Preload only what the first screen shows (menu art, UI atlas, click sounds). Everything else streams in on its own.

## Steps
1. `ReplicatedFirst/LoadingGui` (ScreenGui: `IgnoreGuiInset = true`, `DisplayOrder = 100`, `ResetOnSpawn = false`) with a full-screen opaque background, logo, bar and tip label.
2. `ReplicatedFirst/Loader` (LocalScript) below.
3. Minimum display 1.5 s (starting value) so the screen does not flash; maximum 12 s, then continue anyway.
4. Fade out (0.4 s), then show the title menu: Play (primary, largest, bottom-centre or left third), Shop, Settings; game logo top; one moving background (slow camera orbit) and nothing else.
5. On Play: tween the menu out, restore the camera, enable the HUD.

## Code
LocalScript `ReplicatedFirst/Loader`.
```lua
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local TweenService = game:GetService("TweenService")

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")

local gui = ReplicatedFirst:WaitForChild("LoadingGui"):Clone() :: ScreenGui
gui.Parent = playerGui
ReplicatedFirst:RemoveDefaultLoadingScreen()

local root = gui:WaitForChild("Root") :: CanvasGroup
local fill = root:WaitForChild("Bar"):WaitForChild("Fill") :: Frame
local tip = root:WaitForChild("Tip") :: TextLabel

local TIPS = { "Tip: open the shop with the cart button.", "Tip: pets follow you between worlds." }
tip.Text = TIPS[math.random(#TIPS)]

local started = os.clock()
if not game:IsLoaded() then
	game.Loaded:Wait()
end

-- preload only what the title menu needs
local list: { Instance | string } = { gui }
local menuGui = playerGui:WaitForChild("TitleMenu", 5)
if menuGui then table.insert(list, menuGui) end

local done, total = 0, #list
local function step()
	done += 1
	TweenService:Create(fill, TweenInfo.new(0.2), { Size = UDim2.fromScale(done / total, 1) }):Play()
end

local finished = false
task.spawn(function()
	for _, item in list do
		-- one at a time so the bar moves; failures still count as progress
		pcall(function()
			ContentProvider:PreloadAsync({ item })
		end)
		step()
	end
	finished = true
end)

while not finished and os.clock() - started < 12 do
	task.wait(0.1)
end
local remaining = 1.5 - (os.clock() - started)
if remaining > 0 then task.wait(remaining) end

local fade = TweenService:Create(root, TweenInfo.new(0.4), { GroupTransparency = 1 })
fade:Play()
fade.Completed:Wait()
gui:Destroy()
player:SetAttribute("ClientLoaded", true) -- the UI bootstrap waits for this, then opens the title menu
```
Title menu camera (in the TitleMenu screen module, client):
```lua
local RunService = game:GetService("RunService")
local camera = workspace.CurrentCamera
local focus = Vector3.new(0, 12, 0) -- point of interest, set per map
local orbit: RBXScriptConnection?

local function startOrbit()
	camera.CameraType = Enum.CameraType.Scriptable
	local angle = 0
	orbit = RunService.RenderStepped:Connect(function(dt)
		angle += dt * math.rad(4) -- 4 degrees per second
		local offset = CFrame.Angles(0, angle, 0) * Vector3.new(0, 14, 60)
		camera.CFrame = CFrame.lookAt(focus + offset, focus)
	end)
end

local function stopOrbit()
	if orbit then orbit:Disconnect() end
	camera.CameraType = Enum.CameraType.Custom
end
```

## Pitfalls
- A LocalScript in ReplicatedFirst runs before most of the game exists: use `WaitForChild` with timeouts for everything outside ReplicatedFirst.
- Setting an attribute on the Player from the client does not replicate to the server; it is a local signal only. Tell the server with a remote if it must know.
- Preloading the whole Workspace makes loading slower than the default screen. Keep the list short.
- A fake progress bar that reaches 100 percent and then waits reads as a freeze; end at the real last item.
- While the title menu is open the character still exists and can be attacked: spawn it only after Play (`Players.CharacterAutoLoads = false` plus `LoadCharacter` on the server) or keep it in a safe lobby. With `CharacterAutoLoads` off, StarterGui is not copied until the character loads.
- Hide the HUD and core GUI during the menu; restore them on Play. See Reference - Core GUI control and PlayerGui replication (planned).
- Loading tips are text the localisation system should see; avoid baking them into images.

## Verify in Studio
Not run. Studio loads local assets almost instantly; test with a published place on a phone, and with network throttling, to see real timing.

Related: Reference - Core GUI control and PlayerGui replication (planned), [[Pattern - UI controller architecture]], [[Pattern - UI motion library]], Reference - UI performance (planned)
