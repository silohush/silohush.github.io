---
title: Reference - Game passes and subscriptions
type: reference
region: gameplay
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/monetization/passes.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/monetization/subscriptions.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/MarketplaceService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Players.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [monetization, game-pass, subscription, ownership, brain/gameplay]
---
# Reference - Game passes and subscriptions

**Use when:** selling a permanent perk (pass) or a monthly benefit (subscription).

## Key facts

### Passes
- Ownership: `MarketplaceService:UserOwnsGamePassAsync(userId, gamePassId)` (yields, can throw, client or server). The pass id is not an asset id.
- The engine caches the result and refreshes it when `PromptGamePassPurchaseFinished` fires; a purchase made on the website during the session can take minutes to show.
- Prompt: `MarketplaceService:PromptGamePassPurchase(player, gamePassId)`.
- `MarketplaceService.PromptGamePassPurchaseFinished(player, gamePassId, wasPurchased)` fires on client and server when the prompt closes. Passes do not use `ProcessReceipt`.
- **Free trials exist.** During a trial `UserOwnsGamePassAsync` returns `true` and `PromptGamePassPurchaseFinished` fires with `true`; when the trial ends no event fires and the check returns `false`.
- `MarketplaceService:GetPassOwnershipAsync(player, gamePassId)` returns a dictionary: `Owned` (really bought), `Active` (bought or in trial, same as `UserOwnsGamePassAsync`), and `StartTime` / `EndTime` during a trial. On the client it only works for the local player.
- Rule from the docs: check ownership **every time access matters** (join, spawn, use). Do not save "owns pass" in player data or cache it for the session. Grant permanent one-time bonuses only when `Owned` is true.
- Info: `GetProductInfoAsync(passId, Enum.InfoType.GamePass)`.
- `UserOwnsGamePassAsync` batches automatically when several calls are started together with `task.spawn`.

### Subscriptions
- Ids look like `"EXP-11111111"`. Monthly, auto-renewing, priced in Robux or local currency, paid out in Robux. All subscriptions of a game can be owned at once (no exclusive tiers).
- Prompt: `MarketplaceService:PromptSubscriptionPurchase(player, subscriptionId)`.
- Status (server only): `MarketplaceService:GetUserSubscriptionStatusAsync(player, subscriptionId)` returns `{ IsSubscribed, IsRenewing }`.
- `Players.UserSubscriptionStatusChanged(player, subscriptionId)` fires on the server after the purchase modal closes; re-check status there. A purchase made outside the game is only noticed after prompting or on the next join.
- Eligibility: `PolicyService:GetPolicyInfoForPlayerAsync(player).IsEligibleToPurchaseSubscription`.
- Benefits must last the full paid term and must be the same on every platform.
- Platform membership: `Player.MembershipType` is deprecated; use `Player.HasRobloxSubscription` and `PromptRobloxSubscriptionPurchase` (replaces `PromptPremiumPurchase`).

## Code

```lua
-- Script in ServerScriptService: pass perks re-checked when they matter
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")

local VIP_PASS = 123456789
local SUBSCRIPTION_ID = "EXP-11111111"

local function hasPass(player: Player, passId: number): boolean
	local ok, owns = pcall(function()
		return MarketplaceService:UserOwnsGamePassAsync(player.UserId, passId)
	end)
	return ok and owns -- on error: deny now, the next check retries
end

local function ownsForReal(player: Player, passId: number): boolean
	local ok, info = pcall(function()
		return MarketplaceService:GetPassOwnershipAsync(player, passId)
	end)
	return ok and type(info) == "table" and info.Owned == true
end

local function isSubscribed(player: Player): boolean
	local ok, status = pcall(function()
		return MarketplaceService:GetUserSubscriptionStatusAsync(player, SUBSCRIPTION_ID)
	end)
	return ok and status.IsSubscribed == true
end

local function applyPerks(player: Player)
	-- runtime perks only: attributes read by other server systems
	player:SetAttribute("VIP", hasPass(player, VIP_PASS))
	player:SetAttribute("Subscriber", isSubscribed(player))
end

local function onCharacter(player: Player, character: Model)
	if hasPass(player, VIP_PASS) then -- re-check on every spawn (cached by the engine)
		local humanoid = character:WaitForChild("Humanoid") :: Humanoid
		humanoid.WalkSpeed = 20
	end
end

Players.PlayerAdded:Connect(function(player)
	player.CharacterAdded:Connect(function(character)
		onCharacter(player, character)
	end)
	applyPerks(player)
end)

MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(player, passId, wasPurchased)
	if wasPurchased and passId == VIP_PASS then
		applyPerks(player) -- same perks as on join; may be a trial
		if ownsForReal(player, passId) then
			-- one-time permanent bonus goes here, guarded by a flag in saved data
		end
	end
end)

Players.UserSubscriptionStatusChanged:Connect(function(player, subscriptionId)
	if subscriptionId == SUBSCRIPTION_ID then
		applyPerks(player)
	end
end)
```

## Pitfalls
- Trusting a client remote that says "I bought the pass". The server asks `UserOwnsGamePassAsync` itself.
- Saving `data.passes[id] = true`: the perk outlives a trial or a refund. Check live.
- Granting currency on `PromptGamePassPurchaseFinished` without a saved one-time flag: a trial start, or re-firing, grants again.
- A failed ownership call treated as "owns" gives the perk away; treated as a permanent "does not own" removes it for the session. Deny now, retry at the next check.
- Showing a pass price from a hard-coded number; read `PriceInRobux` on the client so regional and tested prices are right.
- Subscription status checked on the client is not accepted by the API; ask the server.

## Verify in Studio
Not run. `GetPassOwnershipAsync` is present in the 0.750 API dump with the signature above; its dictionary fields come from the passes guide. On first use print the returned table for an owner, a trial user and a non-owner.

Related: [[Reference - Developer products and ProcessReceipt]], [[Reference - Paid random items and PolicyService]], Reference - Humanoid essentials (planned)
