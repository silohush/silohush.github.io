---
title: Recipe - Shop screen and purchase flow
type: recipe
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/monetization/developer-products.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/monetization/passes.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/MarketplaceService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/ProductPurchaseDecision.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [shop, purchase, marketplace, robux, cards, brain/ui]
---
# Recipe - Shop screen and purchase flow

**Use when:** building a shop that sells soft-currency items, game passes and developer products.

## Key facts
- Robux prompts are Roblox's own modal. The client calls `MarketplaceService:PromptProductPurchase(player, productId)` or `:PromptGamePassPurchase(player, passId)`; you cannot restyle or skip the prompt.
- Developer products are granted only inside the server callback `MarketplaceService.ProcessReceipt`, which must return `Enum.ProductPurchaseDecision.PurchaseGranted` after the grant is saved, or `NotProcessedYet` to be retried. The dump also lists a newer `BindReceiptHandler`; this note uses the long-standing callback.
- `PromptProductPurchaseFinished` is documented as not for granting. Use it on the client only to re-enable the button.
- Game passes: `PromptGamePassPurchaseFinished(player, gamePassId, wasPurchased)` fires on the server; check ownership at join with `UserOwnsGamePassAsync(userId, passId)` (yields, wrap in pcall).
- Prices: read with `GetProductInfoAsync(id, Enum.InfoType.Product)` or `Enum.InfoType.GamePass` (field `PriceInRobux`), cached; never hard-code Robux prices in the UI. `GetProductInfo` is deprecated.
- Soft-currency purchases are your own remote: the client sends an item id, the server checks price and balance. See [[Secure remotes checklist]].

## Anatomy (starting values, 1280 x 720 reference)
| Part | Rule |
|---|---|
| Panel | 0.8 x 0.8 of the safe area, max 1100 x 620; dimmed backdrop 0.4 transparency black, Active so clicks do not fall through |
| Header | 64 px: title left, currencies right, 44 px close button top-right |
| Tabs | left column 160 px wide, 52 px rows; on phone 120 px. 3 to 6 tabs |
| Featured | one wide card on top, 2 columns wide, 160 px tall, timer if limited |
| Grid | 4 columns desktop, 3 phone; cards 1:1.25; 12 px gaps |
| Card | icon 60 percent of height, name 1 line truncated, price pill at the bottom; whole card is the button |
| Price pill | currency icon 20 px + number; green when affordable, grey with red number when not |
| States | owned = tick + "Owned", no price; locked = padlock + requirement; sold out = dimmed |

Purchase feedback order: press scale, button shows a spinner and is disabled, server replies, then success (pop, sound, price pill turns into "Owned", currency counter counts down) or failure (shake, short reason).

## Code
Client, inside the shop screen module:
```lua
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local buyItem = ReplicatedStorage.Remotes.BuyItem :: RemoteFunction
local player = Players.LocalPlayer
local busy = false

local function buySoft(card: GuiButton, itemId: string, onResult: (ok: boolean, reason: string?) -> ())
	if busy then return end
	busy = true
	card.Interactable = false
	local called, ok, reason = pcall(buyItem.InvokeServer, buyItem, itemId)
	card.Interactable = true
	busy = false
	onResult(called and ok == true, if called then reason else "Network error")
end

local function buyRobux(productId: number)
	MarketplaceService:PromptProductPurchase(player, productId)
end

local priceCache: { [number]: number } = {}
local function robuxPrice(productId: number): number?
	if priceCache[productId] then return priceCache[productId] end
	local ok, info = pcall(MarketplaceService.GetProductInfoAsync, MarketplaceService, productId, Enum.InfoType.Product)
	if ok and info and info.PriceInRobux then
		priceCache[productId] = info.PriceInRobux
		return info.PriceInRobux
	end
	return nil -- show "..." and retry later
end
```
Server (Script in ServerScriptService):
```lua
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ITEMS = { sword_02 = { price = 250 } }
local PRODUCTS: { [number]: (Player) -> boolean } = {
	[1234567] = function(player) -- placeholder id
		player:SetAttribute("Gems", (player:GetAttribute("Gems") or 0) + 100)
		return true
	end,
}

local lastBuy: { [Player]: number } = {}
ReplicatedStorage.Remotes.BuyItem.OnServerInvoke = function(player, itemId)
	if type(itemId) ~= "string" then return false, "Bad request" end
	local now = os.clock()
	if lastBuy[player] and now - lastBuy[player] < 0.3 then return false, "Too fast" end
	lastBuy[player] = now
	local item = ITEMS[itemId]
	if not item then return false, "Unknown item" end
	local coins = player:GetAttribute("Coins") or 0
	if coins < item.price then return false, "Not enough coins" end
	player:SetAttribute("Coins", coins - item.price)
	-- add the item to the player's saved inventory here
	return true
end

MarketplaceService.ProcessReceipt = function(receipt)
	local player = Players:GetPlayerByUserId(receipt.PlayerId)
	local grant = PRODUCTS[receipt.ProductId]
	if not player or not grant then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	local ok, granted = pcall(grant, player)
	if ok and granted then
		-- persist before answering; record receipt.PurchaseId to stay idempotent
		return Enum.ProductPurchaseDecision.PurchaseGranted
	end
	return Enum.ProductPurchaseDecision.NotProcessedYet
end

Players.PlayerRemoving:Connect(function(player)
	lastBuy[player] = nil
end)
```

## Pitfalls
- Granting from the client or from a `...Finished` event: exploitable and unreliable.
- Returning `PurchaseGranted` before the data save succeeded loses paid items; see [[DataStore safety checklist]].
- Only one `ProcessReceipt` callback can exist per place; a second script silently replaces the first.
- A RemoteFunction can hang if the server errors; the pcall plus a visible spinner timeout (5 s) keeps the UI usable.
- Random paid items need odds shown before purchase; see [[Recipe - Egg hatch and reward reveal screen]].
- Do not show Robux prices as plain text without the Robux icon, and do not fake discounts.

## Verify in Studio
Not run. Studio shows a test prompt that charges nothing (recall); check the granted, declined and server-error paths, and a purchase made just before leaving.

Related: [[Pattern - Themed shop template]], [[Pattern - UI controller architecture]], [[Secure remotes checklist]], [[Example - Star Shop UI]]
