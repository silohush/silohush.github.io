---
title: Recipe - Command bar one-shot scripts
type: recipe
region: studio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/overview.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ChangeHistoryService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ScriptEditorService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Stats.yaml, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [command-bar, studio, automation, selection, brain/studio]
---
# Recipe - Command bar one-shot scripts

**Use when:** a bulk edit in Studio is faster as a few lines of Luau than by hand, or an agent runs edits through `execute_luau`.

## Key facts
- The command bar opens with Ctrl+9 (Cmd+9). It runs with plugin-level security in the Edit data model, so `Selection`, `ChangeHistoryService` and `ScriptEditorService` work there and not in game scripts.
- `ChangeHistoryService:TryBeginRecording(name, displayName?)` returns an identifier, or nil when another recording is open. Close it with `FinishRecording(id, Enum.FinishRecordingOperation.Commit)` (or `.Cancel`). The docs say `SetWaypoint` will be deprecated in favour of recordings.
- There is no triangle count property on `MeshPart`. `Stats.SceneTriangleCount` reports triangles of the rendered scene.

## Code
Each block is one paste for the command bar (Edit mode).
```lua
-- Shared header for blocks that use these names.
local Selection = game:GetService("Selection")
local CollectionService = game:GetService("CollectionService")
local ChangeHistoryService = game:GetService("ChangeHistoryService")

-- 1. Select everything carrying a tag.
Selection:Set(CollectionService:GetTagged("Lava"))

-- 2. Tag the selection.
for _, inst in Selection:Get() do inst:AddTag("Lava") end

-- 3. Batch rename the selection: Crate_01, Crate_02...
for i, inst in Selection:Get() do inst.Name = string.format("Crate_%02d", i) end

-- 4. Anchor every part in Workspace.
for _, d in workspace:GetDescendants() do
	if d:IsA("BasePart") then d.Anchored = true end
end

-- 5. Find unanchored parts and select them.
local loose = {}
for _, d in workspace:GetDescendants() do
	if d:IsA("BasePart") and not d.Anchored then table.insert(loose, d) end
end
Selection:Set(loose) print(#loose, "unanchored")

-- 6. Replace one material with another.
for _, d in workspace:GetDescendants() do
	if d:IsA("BasePart") and d.Material == Enum.Material.Plastic then
		d.Material = Enum.Material.SmoothPlastic
	end
end

-- 7. Measure the selected model.
local model = Selection:Get()[1]
local boxCFrame, boxSize = model:GetBoundingBox()
print(model.Name, boxSize, "centre", boxCFrame.Position)

-- 8. Count instances by class, largest first.
local counts = {}
for _, d in workspace:GetDescendants() do counts[d.ClassName] = (counts[d.ClassName] or 0) + 1 end
local rows = {}
for class, n in counts do table.insert(rows, { class = class, n = n }) end
table.sort(rows, function(a, b) return a.n > b.n end)
for i = 1, math.min(15, #rows) do print(rows[i].n, rows[i].class) end

-- 9. Triangles and draw calls of the rendered scene.
local Stats = game:GetService("Stats")
print(Stats.SceneTriangleCount, "triangles", Stats.SceneDrawcallCount, "draw calls")

-- 10. Insert a ScreenGui with a label.
local gui = Instance.new("ScreenGui")
gui.Name = "DebugHud"
gui.ResetOnSpawn = false
local label = Instance.new("TextLabel")
label.Size = UDim2.fromScale(0.3, 0.08)
label.Position = UDim2.fromScale(0.35, 0.02)
label.Text = "Debug"
label.Parent = gui
gui.Parent = game:GetService("StarterGui")

-- 11. Set attributes on the selection.
for _, inst in Selection:Get() do
	inst:SetAttribute("Price", 100)
	inst:SetAttribute("Zone", "Start")
end

-- 12. Group selected parts into a new Model.
local picked = Selection:Get()
local group = Instance.new("Model")
group.Name = "Group"
group.Parent = picked[1].Parent
for _, inst in picked do inst.Parent = group end
Selection:Set({ group })

-- 13. Snap selected parts and models to a 1 stud grid.
for _, inst in Selection:Get() do
	if inst:IsA("PVInstance") then
		local p = inst:GetPivot()
		local pos = Vector3.new(math.round(p.X), math.round(p.Y), math.round(p.Z))
		inst:PivotTo(p.Rotation + pos)
	end
end

-- 14. Find scripts whose source contains a string.
local ScriptEditorService = game:GetService("ScriptEditorService")
local roots = { workspace, game:GetService("ReplicatedStorage"), game:GetService("ServerScriptService"),
	game:GetService("ServerStorage"), game:GetService("StarterGui"), game:GetService("StarterPlayer") }
for _, root in roots do
	for _, d in root:GetDescendants() do
		if d:IsA("LuaSourceContainer") then
			local ok, source = pcall(ScriptEditorService.GetEditorSource, ScriptEditorService, d)
			if ok and string.find(source, "wait(", 1, true) then print(d:GetFullName()) end
		end
	end
end

-- 15. Wrap any edit in one undo step.
local id = ChangeHistoryService:TryBeginRecording("BulkEdit", "Bulk edit")
if id then
	local ok, err = pcall(function()
		for _, inst in Selection:Get() do inst:SetAttribute("Checked", true) end
	end)
	local op = if ok then Enum.FinishRecordingOperation.Commit else Enum.FinishRecordingOperation.Cancel
	ChangeHistoryService:FinishRecording(id, op)
	if not ok then warn(err) end
end
```

## Pitfalls
- Without a recording (block 15) a bulk edit may not undo as one step; wrap blocks 2 to 13 in it.
- Blocks 7 and 12 assume the selection is not empty; `Selection:Get()[1]` is nil otherwise.
- `workspace:GetDescendants()` on a large map returns a large table; narrow it to a folder when possible.
- To rewrite script text use `ScriptEditorService:UpdateSourceAsync(script, callback)`; the callback must not yield and returning nil cancels.
- These services fail in normal Scripts and LocalScripts.

## Verify in Studio
Nothing here has been run. Try each block on a scratch place first and check that Ctrl+Z reverts block 15 in one step.

Related: [[Reference - Roblox Studio MCP server]], [[Reference - Studio plugins from code]], [[Workflow - API lookup and Luau name check]]
