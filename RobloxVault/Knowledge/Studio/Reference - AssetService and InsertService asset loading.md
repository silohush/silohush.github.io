---
title: Reference - AssetService and InsertService asset loading
type: reference
region: studio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AssetService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/InsertService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/projects/assets/in-experience-asset-creation.md, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [assets, loading, assetservice, insertservice, meshpart, brain/studio]
---
# Reference - AssetService and InsertService asset loading

**Use when:** a running game must load a model by asset ID, build a MeshPart from a mesh ID, or list the places of the game.

## Key facts
- `AssetService:LoadAssetAsync(assetId: number) -> Instance` (yields, server). The docs present it as the current way to load an asset at runtime, ahead of `InsertService:LoadAsset`. The result is a Model that wraps the asset.
- The Model returned by `LoadAssetAsync` is **sandboxed by default**: `Sandboxed` is true and its scripts get no capabilities. Plain parts and meshes work; scripts inside will not do privileged things until you decide to trust them.
- Ownership rule (both services): the asset must be owned by the game's creator, shared with it by the owner, or owned by Roblox. Loading other people's free assets needs "Allow Loading Third Party Assets" switched on in the Studio security settings; it is off by default.
- `InsertService:LoadAsset(assetId)` and `InsertService:LoadAssetVersion(assetVersionId)` still exist and are not flagged deprecated. `InsertService:GetLatestAssetVersionAsync(assetId)` returns the newest version ID. The lowercase `loadAsset`, `Insert`, `GetFreeModels` and similar are deprecated.
- `AssetService:CreateMeshPartAsync(meshContent: Content, options)` builds a MeshPart at runtime. Options keys: `CollisionFidelity`, `RenderFidelity`, `FluidFidelity`. `MeshPart.MeshId` cannot be assigned by scripts; to swap a mesh, create a new MeshPart and call `existing:ApplyMesh(newPart)`.
- `InsertService:CreateMeshPartAsync(meshId, collisionFidelity, renderFidelity)` is the older form with positional arguments.
- `AssetService:GetGamePlacesAsync()` returns pages of the game's places (name and place ID).
- `AssetService:PromptCreatePlatformContentAsync(player, object, assetType)` is the current prompt for players saving creations; at the time of reading it supports EditableImage as an Image only. The name `PromptCreateAssetAsync` from older posts is not in the API dump.
- All of these can fail (moderated asset, wrong owner, network). Wrap in `pcall`.

## Code
```lua
-- Script in ServerScriptService. Loads a model you own and places it.
local AssetService = game:GetService("AssetService")

local ASSET_ID = 0 -- your model's asset ID

local function loadModel(assetId: number): Model?
	local ok, result = pcall(function()
		return AssetService:LoadAssetAsync(assetId)
	end)
	if not ok then
		warn("LoadAssetAsync failed:", result)
		return nil
	end
	return result
end

local container = loadModel(ASSET_ID)
if container then
	-- The asset sits inside the returned Model. Take the first child.
	local asset = container:FindFirstChildWhichIsA("Model") or container:GetChildren()[1]
	if asset then
		if asset:IsA("PVInstance") then
			asset:PivotTo(CFrame.new(0, 10, 0))
		end
		asset.Parent = workspace
	end
	container:Destroy()
end
```
```lua
-- Script in ServerScriptService. Builds a MeshPart from a mesh asset at runtime.
local AssetService = game:GetService("AssetService")

local ok, meshPart = pcall(function()
	return AssetService:CreateMeshPartAsync(Content.fromAssetId(0), { -- your mesh ID
		CollisionFidelity = Enum.CollisionFidelity.Box,
		RenderFidelity = Enum.RenderFidelity.Automatic,
	})
end)
if ok then
	meshPart.Anchored = true
	meshPart.Position = Vector3.new(0, 5, 0)
	meshPart.Parent = workspace
else
	warn(meshPart)
end
```

## Pitfalls
- Loading on the client: do it on the server and let replication carry the result.
- Loading the same asset every round. Load once at start, keep a template in ServerStorage and `Clone` it.
- Trusting scripts inside loaded assets. Keep the sandbox unless the asset is yours and reviewed. Whether moving the asset out of the sandboxed container keeps the restriction was not checked; inspect `Sandboxed` on the moved instance.
- Assuming a load cannot fail: an asset under moderation or owned by another account errors at runtime in the live game even if it worked in Studio for the owner.
- A loaded model is not preloaded: its meshes and textures still stream to clients afterwards. Use `ContentProvider:PreloadAsync` on the client for anything that must be visible at once.
- `LoadAssetAsync` in a tight loop yields each time; load in parallel with `task.spawn` and a small cap (4 at a time, starting value).

## Verify in Studio
Nothing here has been run. On first use confirm the shape of the returned container, the value of `Sandboxed` after re-parenting, and that `Content.fromAssetId` accepts your mesh ID.

Related: [[Reference - MeshPart properties and Part vs MeshPart vs Union]], [[Reference - Audio assets and preloading]], [[Reference - Team Create, version history and packages]]
