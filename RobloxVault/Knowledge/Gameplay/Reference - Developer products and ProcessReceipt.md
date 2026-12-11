---
title: Reference - Developer products and ProcessReceipt
type: reference
region: gameplay
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/MarketplaceService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/monetization/developer-products.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/cloud-services/data-stores/player-data-purchasing.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/ProductPurchaseDecision.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [monetization, developer-products, receipts, idempotent, brain/gameplay]
---
# Reference - Developer products and ProcessReceipt

**Use when:** selling anything repeatable for Robux (currency packs, boosts, skips).

## Key facts
- Prompt: `MarketplaceService:PromptProductPurchase(player, productId)`, from client or server. Only products of the current game can be bought.
- Grant only in `MarketplaceService.ProcessReceipt = function(receiptInfo) ... end`, set **once**, in one server Script, handling every product. It returns `Enum.ProductPurchaseDecision.PurchaseGranted` or `.NotProcessedYet`.
- `receiptInfo` fields: `PurchaseId` (string, unique per purchase), `PlayerId`, `ProductId`, `PlaceIdWherePurchased`, `CurrencySpent`, `CurrencyType`. `CurrencySpent` is the exact Robux paid, even under price tests.
- When the callback runs for unresolved purchases: after a successful purchase, when a later purchase prompt succeeds, and **when the user joins a server**. There is no time-based retry. `NotProcessedYet` is retried only on the next purchase or the next join.
- The callback may yield for as long as the server runs; its result is still accepted.
- No callback set: receipts are auto-acknowledged and gone.
- The same purchase can be delivered on two servers at once (player hops before the first returns), and a `PurchaseGranted` can fail to record, so the receipt comes back. Grants must be **idempotent**, keyed by `PurchaseId`.
- Unresolved purchases are not removed or refunded when the escrow period ends (docs). Do not rely on an automatic refund.
- `PromptProductPurchaseFinished(userId, productId, isPurchased)` only says the prompt closed. Never grant from it.
- Newer alternative: `MarketplaceService:BindReceiptHandler(Enum.ReceiptType.DeveloperProduct, handler, filter?)`, handler returns `Enum.ReceiptDecision.Processed` or `.NotProcessedYet`; a bound handler takes precedence and unmatched receipts fall through to `ProcessReceipt`.
- Product info: `GetProductInfoAsync(productId, Enum.InfoType.Product)` (`Name`, `PriceInRobux`, ...). `GetProductInfo` without `Async` is deprecated. Price: 1 to 1,000,000,000 Robux.
- Products sold outside the game (Store tab, home, search) need a correct `ProcessReceipt`, because the grant happens on the next join.
- Docs notice: cross-game developer product sales are disabled from 30 May 2026.

## Order of operations
Return `PurchaseGranted` only after all four are true (official criteria):
1. `PurchaseId` was not already handled.
2. The grant is applied to the in-memory player data.
3. `PurchaseId` is recorded in that same data.
4. The data is saved to the data store.

With a session-locked profile ([[Pattern - Player data module with session locking]]) steps 1 to 3 are plain table edits and step 4 is one save.

## Code

```lua
-- Script in ServerScriptService (the only place ProcessReceipt is assigned)
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local PlayerData = require(script.Parent.PlayerData)

local MAX_RECEIPTS = 200 -- remembered purchase ids per player

-- productId -> grant function. Grants edit data only; no yields, no errors expected.
local PRODUCTS: { [number]: (data: any) -> () } = {
	[1111111] = function(data)
		data.coins += 1000
	end,
	[2222222] = function(data)
		data.gems += 50
	end,
}

local function waitForData(player: Player, timeout: number): any?
	local deadline = os.clock() + timeout
	while os.clock() < deadline and player.Parent == Players do
		local data = PlayerData.get(player)
		if data then
			return data
		end
		task.wait(0.25)
	end
	return nil
end

local function pruneReceipts(receipts: { [string]: number })
	local ids = {}
	for id in receipts do
		table.insert(ids, id)
	end
	if #ids <= MAX_RECEIPTS then
		return
	end
	table.sort(ids, function(a, b)
		return receipts[a] < receipts[b]
	end)
	for i = 1, #ids - MAX_RECEIPTS do
		receipts[ids[i]] = nil
	end
end

-- Pure decision core, testable without Roblox. save() returns true on success.
local function processReceipt(receipt: any, data: any?, grant: ((data: any) -> ())?, now: number, save: () -> boolean): boolean
	if not data or not grant then
		return false
	end
	if not data.receipts[receipt.PurchaseId] then
		local ok, err = pcall(grant, data)
		if not ok then
			warn(`[Receipt] grant failed for product {receipt.ProductId}: {err}`)
			return false
		end
		data.receipts[receipt.PurchaseId] = now
		pruneReceipts(data.receipts)
	end
	return save() -- already granted in memory: only the save is retried
end

MarketplaceService.ProcessReceipt = function(receipt)
	local player = Players:GetPlayerByUserId(receipt.PlayerId)
	if not player then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	local data = waitForData(player, 30)
	local granted = processReceipt(receipt, data, PRODUCTS[receipt.ProductId], os.time(), function()
		return PlayerData.saveNow(player)
	end)
	if granted then
		return Enum.ProductPurchaseDecision.PurchaseGranted
	end
	return Enum.ProductPurchaseDecision.NotProcessedYet
end
```

```lua
-- LocalScript: prompt from a shop button
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
script.Parent.Activated:Connect(function()
	MarketplaceService:PromptProductPurchase(Players.LocalPlayer, 1111111)
end)
```

## Pitfalls
- Granting, then returning `PurchaseGranted` before the save succeeded: a crash loses a paid item. Save first.
- Keeping "handled ids" only in server memory: the receipt is re-delivered on another server and granted twice.
- A grant that errors halfway (for example spawning a pet model) leaves a half-applied purchase; grants should only change data, and visuals follow from data.
- An unknown `ProductId` must return `NotProcessedYet` and log, not `PurchaseGranted`.
- Pruning the receipt list too hard (under about 50) risks forgetting an id that is still being re-delivered.
- Random rewards bought with Robux, or with currency bought with Robux, fall under [[Reference - Paid random items and PolicyService]].

## Verify in Studio
Not run in Studio. The decision core was run in standalone Luau: first delivery grants once and saves; a failed save returns not-processed and a second delivery does not grant again; unknown product and missing data are not processed. In Studio, test purchases are free: buy once, confirm one grant; force `saveNow` to fail and confirm the grant is not doubled on rejoin.

Related: [[Reference - Game passes and subscriptions]], [[Pattern - Player data module with session locking]], [[Reference - Paid random items and PolicyService]]
