---
title: Pitfalls - Common Roblox scripting and Studio mistakes
type: pitfalls
region: studio
status: docs-read
verified: 2026-12-11
sources: [Tools/data/roblox_api.json (Studio 0.750 API dump), https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/TeleportService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/MarketplaceService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AssetService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/performance-optimization/improve.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/projects/update-games.md]
tags: [pitfalls, scripting, deprecated, security, studio, brain/studio]
---
# Pitfalls - Common Roblox scripting and Studio mistakes

**Use when:** reviewing generated or old code before it ships. Every deprecation below was checked against the API dump on the verified date; the "why" lines for behaviour are standard practice.

## Key facts: deprecated, and what to write instead
| # | Mistake | Write instead |
|---|---|---|
| 1 | `wait()`, `spawn()`, `delay()` | `task.wait()`, `task.spawn()`, `task.delay()`, `task.defer()` |
| 2 | `Instance.new("Part", parent)` | create, set properties, set `Parent` last |
| 3 | `humanoid:LoadAnimation(anim)` | `Animator:LoadAnimation(anim)` on the Humanoid's Animator |
| 4 | `workspace:FindPartOnRay(...)`, `FindPartsInRegion3` | `workspace:Raycast(origin, direction, RaycastParams)`, `workspace:GetPartBoundsInBox(cframe, size, OverlapParams)` |
| 5 | `model:SetPrimaryPartCFrame(cf)` | `model:PivotTo(cf)`, read with `GetPivot()` |
| 6 | `BodyVelocity`, `BodyPosition`, `BodyGyro` | `LinearVelocity`, `AlignPosition`, `AlignOrientation` |
| 7 | `part.Velocity` | `part.AssemblyLinearVelocity` |
| 8 | `instance:Remove()` | `instance:Destroy()` |
| 9 | `player:LoadCharacter()` | `player:LoadCharacterAsync()` |
| 10 | `MarketplaceService:GetProductInfo` | `GetProductInfoAsync` |
| 11 | `player:IsInGroup(id)` | `player:IsInGroupAsync(id)` |
| 12 | `TeleportService:ReserveServer` / `ReserveServerAsync` | set `TeleportOptions.ReservedServerId` to a new GUID and call `TeleportAsync` |
| 13 | `Lighting.Technology` | `Lighting.LightingStyle` |
| 14 | `part.CollisionGroupId` | `part.CollisionGroup` (a name) |
| 15 | `plugin:CreateDockWidgetPluginGui` | `CreateDockWidgetPluginGuiAsync` |

Not flagged deprecated in the dump, despite common belief: `tick()`, `RunService.Heartbeat`, `RunService.RenderStepped`, `InsertService:LoadAsset`, `Debris:AddItem`.

## Pitfalls: behaviour mistakes
16. **Trusting the client.** A remote handler that accepts a price, damage or reward from the client. The server computes these; the client sends intent only ([[Secure remotes checklist]]).
17. **Granting a developer product outside `ProcessReceipt`.** `PromptProductPurchaseFinished` is not proof of payment. Grant in the `MarketplaceService.ProcessReceipt` callback and return `Enum.ProductPurchaseDecision.PurchaseGranted` only after the grant is saved.
18. **Changing state in a LocalScript and expecting others to see it.** Client changes do not replicate. Currency, health and inventory live on the server.
19. **`WaitForChild` on the server for things that already exist, or without a timeout on the client.** On the server, static children are present when scripts run. On the client pass a timeout and handle nil; an "infinite yield possible" warning means a wrong name or a streamed-out instance.
20. **Assuming a part exists on the client with streaming on.** With `Workspace.StreamingEnabled`, distant instances are absent. Use `WaitForChild`, tags with `CollectionService:GetInstanceAddedSignal`, or persistent models.
21. **Leaking connections and threads.** Connecting per player or per character and never disconnecting; loops that outlive their object. Store connections and disconnect on removal; destroy instances you created.
22. **`Touched` used as the truth.** It fires many times and can be triggered by a client that owns the part. Debounce, and re-check distance on the server.
23. **`SetAsync` for player data and no shutdown save.** Use `UpdateAsync`, save on `PlayerRemoving` and in `game:BindToClose`, and wrap every data call in `pcall` ([[DataStore safety checklist]]).
24. **`RemoteFunction:InvokeClient`.** It yields until the client answers; a client that never answers hangs the server thread. Use a RemoteEvent out and another back, with a timeout.
25. **Per-frame work that could be an event.** Polling values in `Heartbeat` or `RenderStepped`, or `while true do task.wait() end` loops per object. Use signals (`GetPropertyChangedSignal`, attribute changed signals) and one central loop.

More, shorter:
- Yielding at the top of a ModuleScript delays every script that requires it.
- Putting server-only modules or secrets in ReplicatedStorage: clients download all of it. Use ServerStorage or ServerScriptService.
- `CharacterAdded` connected after the character already spawned: also handle `player.Character` if it exists.
- UI that does not survive respawn: set `ScreenGui.ResetOnSpawn` on purpose.
- Unanchored map parts: everything falls or costs physics. Anchor static geometry.
- Publishing without restarting servers and wondering why the fix is not live.
- Testing only in solo Test mode: replication bugs appear with two clients.
- Studio access to API services left on while testing destructive data code: Studio writes to live stores.

## Code
```lua
-- Script in ServerScriptService: three of the fixes in one place.
local Players = game:GetService("Players")

local function onCharacter(character: Model)
	local humanoid = character:WaitForChild("Humanoid", 10)
	if not humanoid then
		return
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { character }
	local hit = workspace:Raycast(character:GetPivot().Position, Vector3.new(0, -50, 0), params)
	if hit then
		print(character.Name, "stands on", hit.Instance.Name)
	end
end

Players.PlayerAdded:Connect(function(player)
	if player.Character then
		task.spawn(onCharacter, player.Character)
	end
	player.CharacterAdded:Connect(onCharacter)
end)
```

## Verify in Studio
Nothing here has been run. Run `python3 Tools/api.py check <folder>` on any code before delivery; it flags most of rows 1 to 15 automatically.

Related: [[Secure remotes checklist]], [[DataStore safety checklist]], [[Workflow - API lookup and Luau name check]], [[Reference - task library scheduling]]
