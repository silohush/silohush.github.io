---
title: Technique - Fast building in code
type: technique
region: world
status: docs-read
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/WorldRoot.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/BulkMoveMode.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Model.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/PVInstance.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/WeldConstraint.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Instance.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/CollectionService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/improve.md]
tags: [building, luau, batching, clone, pivot, brain/world]
---
# Technique - Fast building in code

**Use when:** a Luau builder creates hundreds or thousands of parts or models and must stay fast, replicate cleanly and leave hooks for gameplay scripts.

## Key facts
- Set properties first, `Parent` last. Do not use the second argument of `Instance.new(class, parent)`: every later property change then replicates and fires events separately.
- Build a whole chunk under an unparented `Model` or `Folder`, then parent that container to Workspace once.
- `Instance:Clone()` copies an instance and its descendants (skips those with `Archivable = false`); the clone has no parent. Cloning a prepared template is faster and less error-prone than setting 15 properties per part.
- `ServerStorage` does not replicate to clients: keep templates and unused maps there. Use `ReplicatedStorage` only for things clients must clone themselves.
- `PVInstance:PivotTo(cframe)` moves a part or a whole Model by its pivot; `GetPivot()` reads it. `Model:ScaleTo(factor)` scales uniformly about the pivot; `GetScale()` reads the factor. `SetPrimaryPartCFrame` is deprecated.
- `Workspace:BulkMoveTo(partList, cframeList, eventMode?)` moves many parts in one call. Both arrays are sequential and equal length. `Enum.BulkMoveMode.FireCFrameChanged` fires only the CFrame changed signal; default `FireAllEvents`.
- `WeldConstraint` (`Part0`, `Part1`, `Enabled`): keeps two parts' relative offset, taken when both parts are set. It is inactive unless it and its parts are in Workspace. Anchored scenery needs no welds. A part welded to an anchored part behaves anchored.
- Tags: `instance:AddTag("Name")`, `instance:HasTag`, `CollectionService:GetTagged("Name")`, `GetInstanceAddedSignal`. Attributes: `instance:SetAttribute("Price", 100)`, `GetAttribute`.
- The docs warn that creating or destroying very large instance trees at once causes replication spikes; build and load maps in chunks.

## Code
```lua
-- ModuleScript in ServerStorage: batched builder with a per-frame time budget
local Workspace = game:GetService("Workspace")
local ServerStorage = game:GetService("ServerStorage")

local Builder = {}
local BUDGET = 0.008  -- seconds of work per frame before yielding (starting value)

local blockTemplate = Instance.new("Part")
blockTemplate.Anchored = true
blockTemplate.Material = Enum.Material.SmoothPlastic
blockTemplate.TopSurface = Enum.SurfaceType.Smooth
blockTemplate.BottomSurface = Enum.SurfaceType.Smooth
blockTemplate.CanTouch = false

export type Block = { size: Vector3, cframe: CFrame, color: Color3, tag: string? }

-- Builds `blocks` in chunks of `chunkSize` parts; each chunk is parented once.
function Builder.blocks(blocks: {Block}, chunkSize: number, root: Instance)
	local started = os.clock()
	local chunk: Model? = nil
	for i, b in blocks do
		if (i - 1) % chunkSize == 0 then
			if chunk then chunk.Parent = root end
			chunk = Instance.new("Model")
			chunk.Name = "Chunk" .. ((i - 1) // chunkSize + 1)
		end
		local p = blockTemplate:Clone()
		p.Size = b.size
		p.CFrame = b.cframe
		p.Color = b.color
		if b.tag then p:AddTag(b.tag) end
		p.Parent = chunk  -- chunk is not in the DataModel yet: no replication per part
		if os.clock() - started > BUDGET then
			task.wait()
			started = os.clock()
		end
	end
	if chunk then chunk.Parent = root end
end

-- Places clones of a template Model at many CFrames with random uniform scale.
function Builder.props(templateName: string, cframes: {CFrame}, rng: Random, root: Instance)
	local template = ServerStorage:WaitForChild("Props"):WaitForChild(templateName) :: Model
	local holder = Instance.new("Model")
	holder.Name = templateName .. "Set"
	for _, cf in cframes do
		local clone = template:Clone()
		clone:ScaleTo(rng:NextNumber(0.8, 1.35))
		clone:PivotTo(cf)
		clone.Parent = holder
	end
	holder.Parent = root
end

-- Moves existing anchored parts in one call (for example sliding a row of platforms).
function Builder.moveAll(parts: {BasePart}, offset: Vector3)
	local cframes = table.create(#parts)
	for i, part in parts do
		cframes[i] = part.CFrame + offset
	end
	Workspace:BulkMoveTo(parts, cframes, Enum.BulkMoveMode.FireCFrameChanged)
end

return Builder
```
Assemblies that must move as one (a platform with rails, a door with a handle): keep one root part, set every other part `Anchored = false`, add one `WeldConstraint` per part to the root, then either anchor the root and move it by CFrame, or leave it unanchored and drive it with a constraint.

## Pitfalls
- Parenting each part directly to Workspace in a loop: thousands of replication packets and `DescendantAdded` events.
- `task.wait()` inside a builder lets players see and touch a half-built map. Build under ServerStorage or an unparented container and parent chunks last.
- Tweening or setting CFrame on a Model's parts one by one desyncs them; move the root or use `PivotTo`.
- Moving an anchored part by CFrame does not carry players standing on it (see Guide - Interactive map elements (planned)).
- `BulkMoveTo` with `FireCFrameChanged` skips `Position` and `Orientation` changed signals; scripts listening to those will not react.
- Clones keep the template's tags and attributes. Clear or overwrite per-instance data such as owner ids.
- One Model with 10,000 direct children is slow to select and stream; chunk at 200 to 500 parts.

## Verify in Studio
Not run. Time a 5,000-block build with and without chunking, watch the F9 network tab during the build, and confirm tagged parts are found by `CollectionService:GetTagged`.

Related: [[Reference - Part properties for building]], Guide - Map loading and swapping at runtime (planned), [[Technique - Prop scattering rules]], Guide - Workspace organisation and naming (planned)
