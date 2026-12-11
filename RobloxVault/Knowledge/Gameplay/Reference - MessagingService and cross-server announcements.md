---
title: Reference - MessagingService and cross-server announcements
type: reference
region: gameplay
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/MessagingService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/cloud-services/cross-server-messaging.md]
tags: [messaging, cross-server, limits, announcements, brain/gameplay]
---
# Reference - MessagingService and cross-server announcements

**Use when:** one server must tell all other servers of the same game something now: "X hatched a secret pet", an admin broadcast, "a boss spawned", a soft-shutdown signal.

## Key facts
- `MessagingService:PublishAsync(topic, message)` yields until the backend has the message. `MessagingService:SubscribeAsync(topic, callback)` yields until subscribed and returns an `RBXScriptConnection`; `Disconnect()` unsubscribes.
- The callback receives one table: `{ Data = <payload>, Sent = <Unix seconds> }`.
- Topic: a string of 1 to 80 characters. Server only.
- Delivery is **best effort**, usually within 1 to 2 seconds, with no guarantee and no ordering promise. The publishing server also receives its own message if subscribed.
- Limits (documented as subject to change):

| Limit | Maximum |
|---|---|
| Message size | 1 kB |
| Messages sent per game server | 600 + 240 x players in that server, per minute |
| Messages received per topic | 40 + 80 x servers, per minute |
| Messages received for the whole game | 400 + 200 x servers, per minute |
| Subscriptions per game server | 20 + 8 x players in that server |
| Subscribe requests per game server | 240 per minute |

- The per-topic receive limit is the one that bites: with 100 servers a topic takes about 8,040 messages per minute in total, across all publishers.
- Open Cloud can publish to live servers from outside the game.

## Code

```lua
-- Script in ServerScriptService: global announcements with dedupe and a local rate cap
local HttpService = game:GetService("HttpService")
local MessagingService = game:GetService("MessagingService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local TOPIC = "Announce_v1"
local MAX_AGE = 30 -- ignore messages older than this many seconds
local MIN_GAP = 2 -- seconds between publishes from this server

local announceRemote = Instance.new("RemoteEvent")
announceRemote.Name = "Announce"
announceRemote.Parent = ReplicatedStorage

local seen: { [string]: number } = {}
local lastPublish = 0

local function show(kind: string, name: string, itemId: string)
	announceRemote:FireAllClients(kind, name, itemId) -- the client builds the localized text
end

local function publish(kind: string, name: string, itemId: string)
	local now = os.clock()
	if now - lastPublish < MIN_GAP then
		return -- drop instead of queueing: announcements are cosmetic
	end
	lastPublish = now
	local payload = { id = HttpService:GenerateGUID(false), k = kind, n = name, i = itemId }
	if #HttpService:JSONEncode(payload) > 900 then
		return -- stay under the 1 kB message limit
	end
	task.spawn(function()
		local ok, err = pcall(function()
			MessagingService:PublishAsync(TOPIC, payload)
		end)
		if not ok then
			warn("[Announce] publish failed:", err)
			show(kind, name, itemId) -- at least this server sees it
		end
	end)
end

local function subscribe()
	local attempt = 0
	while true do
		local ok, err = pcall(function()
			MessagingService:SubscribeAsync(TOPIC, function(message)
				local data = message.Data
				if type(data) ~= "table" or type(data.id) ~= "string" then
					return
				end
				if os.time() - message.Sent > MAX_AGE or seen[data.id] then
					return
				end
				seen[data.id] = os.clock()
				show(data.k, data.n, data.i)
			end)
		end)
		if ok then
			return
		end
		attempt += 1
		warn("[Announce] subscribe failed:", err)
		task.wait(math.min(2 ^ attempt, 30))
	end
end

task.spawn(subscribe)

task.spawn(function() -- forget old ids
	while true do
		task.wait(60)
		local now = os.clock()
		for id, at in seen do
			if now - at > 120 then
				seen[id] = nil
			end
		end
	end
end)

return publish
```

## Pitfalls
- The limits table above replaces older remembered values (150 + 60 x players and similar). Read the class page again before sizing a chatty system.
- Never use messaging for anything that must happen: currency grants, trades, bans. Write the truth to a data store or memory store and use the message only as a "go look" hint.
- Subscribing once per player (as the official sample does for its own purposes) multiplies subscriptions; one subscription per topic per server is enough for announcements.
- Player names in a broadcast are user-visible text from another server: send ids and item ids, build the sentence on the client, and never broadcast free text typed by a player without filtering.
- Messages can arrive twice or late; dedupe by id and drop by age.
- A solo Studio playtest is a single server, so cross-server delivery cannot be seen there (recall); test with two live servers of a published place.

## Verify in Studio
Not run. In a published test place with two servers: publish from one, confirm arrival on both within a few seconds and that a 1.5 kB payload is rejected.

Related: [[Reference - MemoryStoreService structures and limits]], Pattern - Soft shutdown and server updates (planned), [[Reference - Remote and bindable events]]
