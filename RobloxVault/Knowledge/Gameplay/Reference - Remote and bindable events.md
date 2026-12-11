---
title: Reference - Remote and bindable events
type: reference
region: gameplay
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/scripting/events/remote.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/scripting/events/bindable.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/RemoteEvent.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UnreliableRemoteEvent.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/RemoteFunction.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/BindableEvent.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/BindableFunction.yaml]
tags: [remotes, networking, events, limits, brain/gameplay]
---
# Reference - Remote and bindable events

**Use when:** choosing a remote type, or debugging an argument that arrives as `nil`, a dropped message or a stuck invoke.

## Key facts

| Class | Send | Receive | Delivery |
|---|---|---|---|
| `RemoteEvent` | `FireServer(...)`, `FireClient(player, ...)`, `FireAllClients(...)` | `OnServerEvent(player, ...)`, `OnClientEvent(...)` | reliable, ordered |
| `UnreliableRemoteEvent` | same three methods | same two events | may drop, unordered |
| `RemoteFunction` | `InvokeServer(...)`, `InvokeClient(player, ...)` (both yield) | `OnServerInvoke = function(player, ...)`, `OnClientInvoke` | reliable request and response |
| `BindableEvent` | `Fire(...)` | `Event` | same side only, never crosses the network |
| `BindableFunction` | `Invoke(...)` (yields) | `OnInvoke` callback | same side only |

- `RemoteEvent` and `UnreliableRemoteEvent` both inherit `BaseRemoteEvent` (not creatable).
- Remotes must live where both sides can see them: `ReplicatedStorage` (normal), sometimes `Workspace` or inside a `Tool`.
- Ordering of `RemoteEvent` holds per connection and direction, **across different RemoteEvent instances**: server fires A, B, A and the client receives A, B, A. Ordering is about when handlers start; a handler that yields can be overtaken by the next one.
- No ordering is promised between RemoteEvents and RemoteFunctions. Use one type or add a sequence number when order matters.
- Client to server rate limit: about **500 requests per second per client**, shared by all remotes of the same type. Over the limit a `RemoteEvent` is delayed (still ordered); an `UnreliableRemoteEvent` is dropped.
- `UnreliableRemoteEvent` payload limit: **1000 bytes**; larger payloads are dropped (Studio Output reports the overflow). Values are encoded and compressed, so the size is hard to predict; keep payloads tiny (a few numbers).
- The docs state no byte limit for `RemoteEvent` or `RemoteFunction` payloads. Do not design around a remembered number; keep reliable payloads small and chunk large data yourself (assumption).
- No listener: `RemoteEvent` messages queue (limited by count and memory), then are discarded with `Remote event invocation discarded` in Output. `UnreliableRemoteEvent` discards at once. `RemoteFunction` invocations queue until a callback is assigned.
- `BindableEvent` runs each connected function in its own thread, so one erroring listener does not stop the others. `BindableFunction:Invoke` never resumes if `OnInvoke` was never set.

### What survives the trip (remotes and bindables)
- Sent fine: numbers, strings, booleans, enums, Roblox datatypes, Instances both sides can see, arrays, dictionaries, buffers.
- Tables are **copied**: identity is lost, and tables returned from an invoke are copies too.
- Metatables are stripped.
- Functions arrive as `nil` across a remote.
- Non-string keys (Instances, userdata, functions) are converted to strings.
- Mixed tables (array part plus string keys) can lose elements: send a pure array or a pure dictionary. Avoid `nil` holes in arrays.
- An Instance the receiver cannot see arrives as `nil`: anything under `ServerStorage` or `ServerScriptService` sent to a client, or a client-created part sent to the server.

## Code

```lua
-- Script in ServerScriptService
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local remotes = Instance.new("Folder")
remotes.Name = "Remotes"

local requestDig = Instance.new("RemoteEvent")
requestDig.Name = "RequestDig"
requestDig.Parent = remotes

local cursor = Instance.new("UnreliableRemoteEvent")
cursor.Name = "Cursor"
cursor.Parent = remotes

remotes.Parent = ReplicatedStorage -- parent last so clients see a complete folder

requestDig.OnServerEvent:Connect(function(player: Player, cellId: unknown)
	if type(cellId) ~= "number" or cellId % 1 ~= 0 then
		return
	end
	-- validate range, cooldown and distance here, then apply
end)

local lastSeq: { [Player]: number } = {}
cursor.OnServerEvent:Connect(function(player: Player, seq: unknown, x: unknown, z: unknown)
	if type(seq) ~= "number" or type(x) ~= "number" or type(z) ~= "number" then
		return
	end
	if seq <= (lastSeq[player] or 0) then
		return -- unordered channel: ignore stale packets
	end
	lastSeq[player] = seq
end)

game:GetService("Players").PlayerRemoving:Connect(function(player)
	lastSeq[player] = nil
end)
```

```lua
-- LocalScript in StarterPlayerScripts
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local remotes = ReplicatedStorage:WaitForChild("Remotes")
local requestDig = remotes:WaitForChild("RequestDig") :: RemoteEvent
requestDig:FireServer(42)
```

## Pitfalls
- The first server argument is the real `Player`, added by the engine. Every other argument is attacker-controlled, including any "player" you ask the client to send.
- `InvokeClient` is a trap: a client error propagates to the server, a disconnect throws, and a client that never returns leaves the server thread yielding forever. Use `FireClient` plus a reply event when the server needs an answer.
- A property change and a `FireAllClients` sent in the same frame can arrive in either order. Send the needed state in the remote payload or wait for the instance on the client.
- Connecting `OnClientEvent` late is fine for `RemoteEvent` (queued) but loses `UnreliableRemoteEvent` messages.
- Firing a remote every frame per player multiplies quickly; batch, or use attributes for slow-changing state.

## Verify in Studio
Not run in Studio. On first use: send a payload over 1000 bytes on an `UnreliableRemoteEvent` and confirm the Output warning; send a mixed table and inspect what arrives.

Related: [[Pattern - Typed remote layer with validation and rate limits]], [[Secure remotes checklist]], Checklist - Anti-exploit sanity checks by system (planned)
