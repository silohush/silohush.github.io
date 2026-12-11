---
title: Recipe - Egg hatch and reward reveal screen
type: recipe
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/monetization/paid-random-items.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/PolicyService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GuiService.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [egg-hatch, reveal, rng, odds, policy, brain/ui]
---
# Recipe - Egg hatch and reward reveal screen

**Use when:** presenting a random reward: egg hatch, crate, wheel spin, RNG roll.

## Key facts
- The server rolls the result **before** any animation. The client only plays a presentation of a result it was given. Skipping or leaving cannot change the outcome.
- Roblox policy for random items bought with Robux, or with currency that can be bought with Robux:
  - every possible outcome and its numeric odds must be visible before purchase;
  - odds are percentages and the final outcomes total exactly 100 percent (rounding needs a stated disclaimer);
  - if the list is too long for the screen, a pop-up opened by a button labelled with a word such as "Info" or "Details" is acceptable; a bare (i) symbol is not;
  - luck boosts, pity systems and one-time outcomes must update the shown odds for that player;
  - the same applies when Robux buys keys, tickets or gems that are then spent on the roll.
- `PolicyService:GetPolicyInfoForPlayerAsync(player)` returns a dictionary with `ArePaidRandomItemsRestricted`. When true the player must not use paid random items: hide them, block with a message, or offer a direct purchase or a free path instead.
- Rewards earned purely by play (no payment path) do not need odds, but showing them costs nothing.

## Timeline (starting values)
| Time | Beat |
|---|---|
| 0.0 | Dim the world (backdrop to 0.35 transparency), hide HUD, egg scales in 0.25 s Back Out |
| 0.3 to 1.5 | Three wobbles, each faster and wider (8, 12, 16 degrees); tick sound each |
| 1.5 | Crack: white flash 0.1 s, egg scales to 1.3 and fades |
| 1.6 | Reward pops 0 to 1 (0.3 s Back Out); rarity-coloured rays rotate behind it |
| 1.8 | Name, rarity label and "New!" tag fade in; odds line under the name ("1 in 200") |
| 2.6 | "Tap to continue" appears; auto-close after 4 s |
Rarer results get longer build-up (+0.4 s per tier) and a second flash, never a different skip rule. Any press after 0.3 s skips to the 1.8 s state. With reduced motion, jump straight to the result with a fade.

## Code
Server (Script): roll and report.
```lua
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local PolicyService = game:GetService("PolicyService")

local EGG = { -- weights in percent; must total 100
	{ id = "cat", rarity = "Common", weight = 60 },
	{ id = "fox", rarity = "Rare", weight = 30 },
	{ id = "owl", rarity = "Epic", weight = 9.5 },
	{ id = "dragon", rarity = "Legendary", weight = 0.5 },
}

local function roll(luck: number): any
	-- luck multiplies the weight of non-common outcomes; odds shown to the player use the same maths
	local total, weights = 0, {}
	for i, entry in EGG do
		local w = if i == 1 then entry.weight else entry.weight * luck
		weights[i] = w
		total += w
	end
	local r = Random.new():NextNumber() * total
	for i, entry in EGG do
		r -= weights[i]
		if r <= 0 then return entry end
	end
	return EGG[1]
end

local restricted: { [Player]: boolean } = {}
ReplicatedStorage.Remotes.Hatch.OnServerInvoke = function(player)
	if restricted[player] == nil then
		local ok, info = pcall(PolicyService.GetPolicyInfoForPlayerAsync, PolicyService, player)
		restricted[player] = not ok or info.ArePaidRandomItemsRestricted == true
	end
	if restricted[player] then return nil, "Unavailable" end
	-- check and deduct the price here, then:
	local result = roll(player:GetAttribute("Luck") or 1)
	-- grant and save here, before returning
	return { id = result.id, rarity = result.rarity }
end
```
Client: odds text and the reveal with skip (in the hatch screen module).
```lua
local GuiService = game:GetService("GuiService")
local TweenService = game:GetService("TweenService")

local function oddsLines(egg, luck: number): { string }
	local total, lines = 0, {}
	for i, e in egg do total += if i == 1 then e.weight else e.weight * luck end
	for i, e in egg do
		local w = if i == 1 then e.weight else e.weight * luck
		table.insert(lines, string.format("%s  %.2f%%", e.id, w / total * 100))
	end
	return lines
end

local function reveal(ui, result)
	local skipped = false
	local skipConn = ui.Backdrop.Activated:Connect(function() skipped = true end)
	local function wait(t: number)
		local stop = os.clock() + t
		while not skipped and os.clock() < stop do task.wait() end
	end

	ui.Reward.Visible = false
	ui.Egg.Visible = true
	if not GuiService.ReducedMotionEnabled then
		for i, degrees in { 8, 12, 16 } do
			if skipped then break end
			local t = TweenInfo.new(0.4 - i * 0.08, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, 1, true)
			ui.Egg.Rotation = -degrees
			TweenService:Create(ui.Egg, t, { Rotation = degrees }):Play()
			wait(t.Time * 4)
		end
	end
	skipConn:Disconnect()
	ui.Egg.Visible = false
	ui.Egg.Rotation = 0
	ui.Reward.Image = result.icon
	ui.Name.Text = result.name
	ui.Rarity.Text = result.rarity
	ui.Reward.Visible = true
	Motion.pop(ui.Reward)
	local close = false
	local closeConn = ui.Backdrop.Activated:Connect(function() close = true end)
	local stop = os.clock() + 4
	while not close and os.clock() < stop do task.wait() end
	closeConn:Disconnect()
end
```

## Pitfalls
- Rolling on the client, or rolling after the animation, lets exploiters reroll. Roll, grant and save first.
- Shown odds computed with different maths from the roll will drift; use one shared table module for both.
- Hiding odds behind an unlabelled icon, or showing only rarity names without numbers, breaks the policy.
- A failed policy call is treated as restricted above; decide this on purpose.
- Multi-hatch (x3, x10): show all results on one summary screen after one short animation; ten full sequences in a row is the usual complaint.
- Auto-hatch needs its own stop button on screen at all times.

## Verify in Studio
Not run. Check the tween reverse timing for the wobble, skip during each beat, and that percentages printed by `oddsLines` total 100.00.

Related: [[Recipe - Shop screen and purchase flow]], [[Pattern - UI motion library]], Guide - Colour tokens themes and rarity ladder (planned), [[Reference - ViewportFrame and 3D item previews]]
