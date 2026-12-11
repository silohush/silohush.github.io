---
title: Reference - TeleportService and reserved servers
type: reference
region: gameplay
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/TeleportService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/TeleportOptions.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/TeleportAsyncResult.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/projects/teleport.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/projects/teleport-private-servers.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Player.yaml]
tags: [teleport, reserved-server, places, security, brain/gameplay]
---
# Reference - TeleportService and reserved servers

**Use when:** moving players between places, into a private match server, or to a specific server.

## Key facts
- One method for new work: `TeleportService:TeleportAsync(placeId, players, teleportOptions?)`. **Server only**, yields, returns a `TeleportAsyncResult` (`.PrivateServerId`). At most **50 players** per call; group teleports only within one experience.
- `TeleportOptions` (create with `Instance.new("TeleportOptions")`). Set at most one routing field, or the call errors:
  - `ReservedServerId: string` - a GUID **you generate**. The first teleport with a new id creates the reserved server; reusing the id sends more players to the same one.
  - `ServerInstanceId: string` - the `JobId` of a public server.
  - `VipServerId: string` - the `PrivateServerId` of a player-bought private server.
  - `ForcePublicServer: boolean` - skip the "return to my VIP server" inference.
  - `:SetTeleportData(value)` / `:GetTeleportData()`.
- **Deprecated:** `ReserveServer`, `ReserveServerAsync`, `TeleportOptions.ShouldReserveServer`, `TeleportOptions.ReservedServerAccessCode`, `Teleport`, `TeleportToPrivateServer`, `TeleportToPlaceInstance`, `TeleportPartyAsync`, `TeleportToSpawnByName`. The replacement for all of them is `TeleportAsync` plus `ReservedServerId = HttpService:GenerateGUID(false)`.
- On arrival: `player:GetJoinData()` returns `{ SourceGameId, SourcePlaceId, Members, TeleportData, ... }`. `SourcePlaceId` and `TeleportData` are only present when a **server** started the teleport. On the client, `TeleportService:GetLocalPlayerTeleportData()`.
- In a reserved server `game.PrivateServerId` equals the `ReservedServerId` used and `game.PrivateServerOwnerId == 0`. `game.JobId` changes if that server restarts; the reserved id does not.
- Failure paths: `TeleportAsync` can throw (wrap in `pcall`, retry a few times), and a started teleport can still fail, firing `TeleportService.TeleportInitFailed(player, teleportResult, errorMessage, placeId, teleportOptions)` on server and client, once per player. The `teleportOptions` it passes are rebuilt for an exact retry.
- `Enum.TeleportResult`: `Success`, `Failure`, `GameNotFound`, `GameEnded`, `GameFull`, `Unauthorized`, `Flooded`, `IsTeleporting`. Retry `Failure` after about 1 s and `Flooded` after about 15 s (values from the official sample); treat the rest as final.
- Custom loading screen: `TeleportService:SetTeleportGui(screenGui)` on the client before the teleport; scripts inside do not run.
- Dashboard setting **Access Control for Places**: "Secure within universe only" means non-start places can only be entered by server-initiated teleports from this game. Use it for match places and progression-gated places.

## Code

```lua
-- ModuleScript: ServerScriptService/Teleporter
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local TeleportService = game:GetService("TeleportService")

local ATTEMPTS = 5
local RETRY_DELAY = 1
local FLOOD_DELAY = 15

local Teleporter = {}

local function attempt(placeId: number, players: { Player }, options: TeleportOptions?): boolean
	for i = 1, ATTEMPTS do
		local present = {}
		for _, player in players do
			if player.Parent == Players then
				table.insert(present, player)
			end
		end
		if #present == 0 then
			return false
		end
		local ok, err = pcall(function()
			return TeleportService:TeleportAsync(placeId, present, options)
		end)
		if ok then
			return true
		end
		warn(`[Teleport] attempt {i} failed: {err}`)
		task.wait(RETRY_DELAY * i)
	end
	return false
end

-- Send a party to a fresh private match server. Returns the reserved id for late joiners.
function Teleporter.toNewMatch(placeId: number, players: { Player }, matchInfo: { [string]: any }): (boolean, string)
	local reservedId = HttpService:GenerateGUID(false)
	local options = Instance.new("TeleportOptions")
	options.ReservedServerId = reservedId
	options:SetTeleportData({ mode = matchInfo.mode, from = game.PlaceId }) -- cosmetic only
	return attempt(placeId, players, options), reservedId
end

function Teleporter.toExistingMatch(placeId: number, players: { Player }, reservedId: string): boolean
	local options = Instance.new("TeleportOptions")
	options.ReservedServerId = reservedId
	return attempt(placeId, players, options)
end

function Teleporter.toPlace(placeId: number, players: { Player }): boolean
	return attempt(placeId, players, nil)
end

TeleportService.TeleportInitFailed:Connect(function(player, result, message, placeId, options)
	if result == Enum.TeleportResult.Flooded then
		task.wait(FLOOD_DELAY)
	elseif result == Enum.TeleportResult.Failure then
		task.wait(RETRY_DELAY)
	else
		warn(`[Teleport] {player.Name} cannot teleport: {result.Name} {message}`)
		return -- tell the player and put them back in the lobby flow
	end
	attempt(placeId, { player }, options)
end)

return Teleporter
```

```lua
-- Script in the destination place
local Players = game:GetService("Players")
local IS_RESERVED = game.PrivateServerId ~= "" and game.PrivateServerOwnerId == 0

Players.PlayerAdded:Connect(function(player)
	local join = player:GetJoinData()
	local data = join.TeleportData -- nil when the player joined directly
	local mode = if type(data) == "table" and type(data.mode) == "string" then data.mode else "default"
	-- load the real profile from the data store; never from teleport data
end)
```

## Pitfalls
- Teleport data is unencrypted and visible to the client, and the client-side `GetLocalPlayerTeleportData` value can be spoofed. Carry ids and cosmetic choices only; currency, inventory and match results travel through data stores or memory stores keyed by user id or reserved id. On the server, read `GetJoinData().TeleportData` only after checking `SourceGameId == game.GameId`.
- Save the player's data **before** teleporting and release the session lock, or the destination waits out the lock. See [[Pattern - Player data module with session locking]].
- To let friends join a match later, store the reserved id (data store or memory store) under a lobby or party key; in a Team Test `PrivateServerId` may not equal the id you set, so always reuse your own id.
- Studio: only `TeleportAsync` works in Test and Team Test; `JobId` and `PrivateServerId` are empty in Test mode.
- Teleports are disabled during moderation shutdowns, and a full destination returns `GameFull`.
- Calling teleport from a client `RemoteEvent` handler without checks lets players send others anywhere; the server decides who and where.

## Verify in Studio
Not run. In a published two-place test: confirm the reserved server is created on first use of an id, a second teleport with the same id joins it, and `GetJoinData().TeleportData` arrives.

Related: Pattern - Soft shutdown and server updates (planned), [[Reference - MemoryStoreService structures and limits]], [[Pattern - Round state machine with replicated timer]]
