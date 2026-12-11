---
title: Reference - Content maturity and safety rules for design
type: reference
region: studio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/promotion/content-ratings.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/publishing/kids-and-select.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/monetization/paid-random-items.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/monetization/index.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/promotion/social-media-links.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/production/promotion/experience-notifications.md, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [policy, safety, maturity, compliance, design, brain/studio]
---
# Reference - Content maturity and safety rules for design

**Use when:** choosing a theme, a monetisation feature or a social feature, before building it. This note lists only what the creator docs state; the full Community Standards and Terms were not read for it.

## Key facts
**Maturity rating decides the audience** (as read on the verified date; this system changed recently)
| Content maturity | Who can play |
|---|---|
| Minimal or Mild | eligible for Roblox Kids (ages 5 to 8) and Roblox Select (9 to 15) after meeting the extra publishing requirements, and everyone older |
| Moderate | Select (9 to 15) and standard Roblox (16+) |
| Content May Vary | age-checked 16+ only; this is what a game gets when the creator declines the detailed questions |
| Restricted | age-verified 18+ |

- The rating comes from a questionnaire. Answer for the **most extreme** content, and resubmit whenever content changes. No rating means restricted playability.
- Design choices that raise the minimum age by themselves, per the questionnaire page: a social hangout as the main purpose (16+, and 18+ with private spaces), free-form user creation that others see (16+), sensitive issues as the main theme (16+), content from other games shown inside yours (13+). There are also questions on AI interaction, media sharing and continuous media feeds.
- **Gambling**: playable gambling, including simulated gambling with no real money, is prohibited. Depictions that are not playable push the age to 13+.
- Graded question groups: violence and blood, fear, sexuality and dating, gambling, language, controlled substances, crude humour, digital purchases, social features. More intensity and realism means a higher rating. Misrepresenting the game can lead to moderation; uploaded assets are moderated separately from the rating.

**Paid random items** (loot boxes, eggs, spins, gacha bought with Robux or with currency bought with Robux)
- Show every possible outcome and its actual numerical odds **before** purchase. Percentages must total exactly 100 % (a rounding note is allowed).
- The odds must be reachable from a clearly labelled button such as "Info" or "Details"; a bare icon is not enough.
- It covers indirect purchases too: keys, tickets or premium currency that buy the roll.
- Luck boosts and pity systems must be explained with numbers, and shown odds must update when they apply.
- Rewards earned only through free play are exempt.
- Some regions forbid them: read `PolicyService:GetPolicyInfoForPlayerAsync(player)` and respect `ArePaidRandomItemsRestricted` and `IsPaidItemTradingAllowed`.

**Honest selling**
- Discounts must be real; no fake scarcity, no countdown that restarts by itself, no pressure wording aimed at minors.
- Experience notifications reach only opted-in users aged 13+, at most one per user per day per game, and must be personal and actionable, not adverts.
- Social media links are shown only to age-verified 16+ users; up to three links.

## Code
```lua
-- Script in ServerScriptService: decide per player whether paid random items may be sold.
local PolicyService = game:GetService("PolicyService")
local Players = game:GetService("Players")

local function canSellRandomItems(player: Player): boolean
	local ok, info = pcall(function()
		return PolicyService:GetPolicyInfoForPlayerAsync(player)
	end)
	if not ok then
		return false -- fail closed: do not sell if policy is unknown
	end
	return info.ArePaidRandomItemsRestricted ~= true
end

Players.PlayerAdded:Connect(function(player)
	player:SetAttribute("CanBuyRandomItems", canSellRandomItems(player))
end)
```
The attribute only drives which shop UI the client shows; the server must check `canSellRandomItems` again inside the purchase path.

## Design rules that follow
- Choose the target rating first, then cut content to fit it. A horror game aiming at Mild cannot have realistic blood.
- An egg or crate shop needs an odds screen in the first build, not after launch (Guide - Genre template RNG collect and upgrade (planned)).
- No slot machines, roulette or card betting as playable features, even with free currency.
- Text chat alternatives, free drawing and user-made signs are user-generated content: they need text filtering (through `TextService`; recall, unchecked here) and raise the rating questions.
- Trading systems must honour `IsPaidItemTradingAllowed`.

## Pitfalls
- Treating policy as static. The rating tiers, the Kids and Select programme and the publishing fee were all new at the time of reading. Re-read before launch.
- Hiding odds behind an unlabelled "i" icon, or showing odds that ignore an active luck boost.
- Checking policy on the client only.
- Assuming "it is only cosmetic" exempts a paid random item. It does not.

## Verify in Studio
Nothing here has been run. `GetPolicyInfoForPlayerAsync` results differ by region and account age; test with the Player Emulator's region setting.

Related: [[Checklist - Publishing an experience]], Guide - Monetisation design within Roblox rules (planned), Guide - Retention systems and their costs (planned)
