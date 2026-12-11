---
region: ui
evidence: docs-read
title: Pattern - One shop layout, many themes
type: pattern
domain: ui
tags: [shop, theme, template, events, tokens, draft, brain/occipital]
difficulty: intermediate
roblox_verified: 2026-12
tested_in_studio: false
sources: [user references: Radioactive, Yin Yang, Santa's, Ocean, Halloween and Baddie shops]
related: [[UI styling classes - reference]], [[Intake log - batch 1]], [[Intake log - batch 2]]
---

# Pattern - One shop layout, many themes

## Status
Layout and theming approach read from your references. Code is my draft.

## What the references show
The Radioactive and Yin Yang event shops share one layout: header (icon, title), three info pills (tokens, +1 token per launch, event timer), featured item with an OWNED or price state, three perk bullets, UNLOCKED / EQUIP, footer tip, "SCROLL FOR MORE" tag, corner stickers. Only the theme changes. Santa's, Ocean, Halloween and Baddie shops reuse the same ideas: banner featured item, row of three cards with a ribbon tag (BEST DEAL, TODAY ONLY, MOST LOOT), price pill with currency icon.

## Pattern
Separate structure from theme.
Structure nodes: Header, InfoPills[3], Featured, Perks[3], ActionButton, Footer, ScrollHint, CornerStickers[4], DealCards[n].
Theme tokens: palette (primary, secondary, panel, text, outline), font, header art, border 9-slice asset, sticker assets, card backgrounds, particle set.

```lua
export type Theme = {
	name: string,
	panel: Color3, header: Color3, accent: Color3, text: Color3, outline: Color3,
	headerImage: string, borderImage: string, stickers: { string },
}

local function applyTheme(shop: Frame, theme: Theme)
	shop.BackgroundColor3 = theme.panel
	shop.Header.BackgroundColor3 = theme.header
	shop.Header.Title.TextColor3 = theme.text
	shop.Header.Title.UIStroke.Color = theme.outline
	-- images: shop.Border.Image = theme.borderImage (9-slice, ScaleType Slice)
end
```
Add a theme by adding a table and assets, not new layout code.

## Rules observed in references
- Always show a price pill and a state (price, OWNED, UNLOCKED).
- Ribbon tags sit on the card's top-left corner.
- Egg banners show every outcome with its percentage; the percentages sum to 100 (40, 30, 20, 10 in the references).
- Odds disclosure for paid random items is a policy requirement; check current Roblox policy before launch (not researched yet).

## Check
Switch themes at runtime and confirm nothing moves.
