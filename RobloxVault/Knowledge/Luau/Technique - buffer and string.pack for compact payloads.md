---
title: Technique - buffer and string.pack for compact payloads
type: technique
region: luau
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/buffer.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/libraries/string.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UnreliableRemoteEvent.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/scripting/events/remote.md]
tags: [luau, buffer, networking, serialization, brain/luau]
---
# Technique - buffer and string.pack for compact payloads

**Use when:** a remote fires many times per second (projectiles, hit reports, position snapshots) or a payload must stay under the 1,000 byte `UnreliableRemoteEvent` limit.

## Key facts
- A `buffer` is a fixed-size mutable block of bytes. `buffer.create(size)` zero-fills; maximum size 1 GiB (1,073,741,824 bytes). It cannot grow; allocate a new one and `buffer.copy`.
- Offsets are 0-based byte offsets. Any read or write outside the buffer throws `buffer access out of bounds`.
- Integers and floats are little-endian.
- Read/write pairs: `i8 u8 i16 u16 i32 u32 f32 f64`, for example `buffer.writeu16(b, offset, value)` and `buffer.readu16(b, offset)`. There is no 64-bit integer type; use `f64` (exact integers up to 2^53).
- Out-of-range integers are not rejected, they wrap: writing 300 with `writeu8` stores 44. Clamp before writing.
- `buffer.writestring(b, offset, s, count?)`, `buffer.readstring(b, offset, count)`. Strings carry no length; write the length yourself first.
- `buffer.writebits(b, bitOffset, bitCount, value)` and `buffer.readbits(b, bitOffset, bitCount)` handle 0 to 32 bits at a bit offset, for sub-byte packing.
- `buffer.len(b)`, `buffer.copy(target, targetOffset, source, sourceOffset?, count?)`, `buffer.fill(b, offset, value, count?)`, `buffer.fromstring(s)`, `buffer.tostring(b)`.
- The Roblox page also lists `buffer.readvectorf32x3`/`writevectorf32x3` (three f32 as a vector) and the `x2` variants. They were missing from the standalone Luau build used for testing, so the code below does not rely on them.
- Buffers pass through RemoteEvents, UnreliableRemoteEvents and BindableEvents; the receiver gets a copy, never the same object. The engine compresses buffers in transit, so the wire size can differ from `buffer.len`.
- The buffer page positions the library as the replacement for `string.pack`/`string.unpack`. `string.pack(fmt, ...)` still works and is handy for one-liners. Format letters follow Lua 5.3: `<` little-endian, `>` big-endian, `b/B` i8/u8, `h/H` i16/u16, `i4/I4` (or `iN/IN`, N bytes), `f` f32, `d` f64, `z` zero-terminated string, `sN` string with an N-byte length prefix. `string.packsize(fmt)` gives the size for fixed-size formats. `string.unpack(fmt, data, start?)` returns the values plus the next unread position.
- `string.pack` does range-check unsigned integers (`"<I1"` with 300 throws `unsigned overflow`).

Size comparison for one hit report: a table `{kind = 3, critical = true, damage = 123.4, position = Vector3}` sends key names and type tags with every fire; the layout below is always 16 bytes.

## Code
```lua
--!strict
-- ModuleScript: ReplicatedStorage/Shared/HitPacket
-- Layout (little-endian), 16 bytes total:
--   0  u8   kind
--   1  u8   flags (bit 0 = critical, bit 1 = headshot)
--   2  u16  damage * 10 (0..6553.5)
--   4  f32  x
--   8  f32  y
--   12 f32  z
local HitPacket = {}

local SIZE = 16

export type Hit = { kind: number, critical: boolean, headshot: boolean, damage: number, position: Vector3 }

function HitPacket.encode(hit: Hit): buffer
	local b = buffer.create(SIZE)
	buffer.writeu8(b, 0, hit.kind)
	buffer.writeu8(b, 1, (if hit.critical then 1 else 0) + (if hit.headshot then 2 else 0))
	buffer.writeu16(b, 2, math.clamp(math.round(hit.damage * 10), 0, 65535))
	buffer.writef32(b, 4, hit.position.X)
	buffer.writef32(b, 8, hit.position.Y)
	buffer.writef32(b, 12, hit.position.Z)
	return b
end

-- Returns nil for anything that is not exactly one well-formed packet.
function HitPacket.decode(value: unknown): Hit?
	if typeof(value) ~= "buffer" then
		return nil
	end
	local b = value :: buffer
	if buffer.len(b) ~= SIZE then
		return nil
	end
	local flags = buffer.readu8(b, 1)
	local x, y, z = buffer.readf32(b, 4), buffer.readf32(b, 8), buffer.readf32(b, 12)
	if x ~= x or y ~= y or z ~= z then
		return nil -- NaN check: a float field can carry NaN
	end
	return {
		kind = buffer.readu8(b, 0),
		critical = bit32.btest(flags, 1),
		headshot = bit32.btest(flags, 2),
		damage = buffer.readu16(b, 2) / 10,
		position = Vector3.new(x, y, z),
	}
end

return HitPacket
```
Server Script in `ServerScriptService` receiving it (the client calls `HitRemote:FireServer(HitPacket.encode(hit))`):
```lua
--!strict
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local HitPacket = require(ReplicatedStorage.Shared.HitPacket)
local hitRemote = ReplicatedStorage:WaitForChild("HitRemote") :: UnreliableRemoteEvent

hitRemote.OnServerEvent:Connect(function(player: Player, payload: unknown)
	local hit = HitPacket.decode(payload)
	if not hit then
		return -- malformed: wrong type, wrong size or NaN
	end
	-- still validate ranges and plausibility; the bytes come from the client
	if hit.kind > 4 or hit.damage > 500 then
		return
	end
	print(player.Name, hit.kind, hit.damage, hit.position)
end)
```
The same layout as a string, when a buffer is not wanted:
```lua
local FORMAT = "<BBHfff" -- u8, u8, u16, f32, f32, f32 = 16 bytes
local packed = string.pack(FORMAT, 3, 1, 1234, 1.5, -2.25, 1000.125)
print(#packed, string.packsize(FORMAT)) --> 16 16
local kind, flags, damageTimes10, x, y, z = string.unpack(FORMAT, packed)
```

## Pitfalls
- Never trust the length or the content of a client buffer. Check `typeof(value) == "buffer"` and `buffer.len` before the first read, otherwise a short buffer throws inside the handler.
- Float fields can carry NaN or infinity. Check `x == x` and a magnitude limit before using them as positions.
- `f32` keeps about 7 significant digits: coordinates beyond roughly 16,000 studs lose sub-0.001 precision. Quantise when the range is known (position * 100 as `i32`, angle as `u16`).
- Always pass `<` in `string.pack` formats so the layout does not depend on native alignment or byte order.
- Compact binary is harder to debug than tables. Keep encode and decode in one module with the layout documented at the top, and add a version byte once the layout is live.
- Do not use buffers for rare events (a purchase, a menu click). The saving is irrelevant there and tables are clearer.

## Verify in Studio
`encode`/`decode`, the wrap-on-overflow behaviour, the bounds errors, `writebits` and the `string.pack` sizes were executed in the standalone Luau CLI (with `Vector3` stubbed). Not run in Studio. On first use, fire one packet across a real remote and confirm `typeof(payload) == "buffer"` on the server.

Related: [[Secure remotes checklist]], [[Reference - Luau strings patterns and formatting]], Guide - Client server boundary basics (planned)
