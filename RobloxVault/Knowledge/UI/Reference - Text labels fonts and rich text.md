---
title: Reference - Text labels fonts and rich text
type: reference
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/TextLabel.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/Font.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/Font.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/TextService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GetTextBoundsParams.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/UITextSizeConstraint.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/rich-text.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/text-filtering.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/animation.md]
tags: [text, textlabel, fontface, richtext, filtering, brain/ui]
---
# Reference - Text labels fonts and rich text

**Use when:** setting up any TextLabel, TextButton or TextBox, measuring text, or showing text a player typed.

## Key facts
- Font: use `FontFace` (a `Font` datatype). `Enum.Font` and the `Font` property are documented as legacy and hidden. Build with `Font.new(family, weight?, style?)`, `Font.fromName("FredokaOne", weight?, style?)`, `Font.fromEnum(Enum.Font.X)`, `Font.fromId(assetId, ...)`. Defaults: `Enum.FontWeight.Regular`, `Enum.FontStyle.Normal`. Family path: `rbxasset://fonts/families/<Name>.json`.
- `TextSize` (float) is the line height in pixels. `TextScaled = true` ignores TextSize, turns on wrapping, and scales up to 100 unless a `UITextSizeConstraint` (`MinTextSize`, `MaxTextSize`, never below 9) limits it. TextScaled text does **not** follow the player's `GuiService.PreferredTextSize`.
- `TextWrapped` breaks at whitespace; lines that do not fit vertically are not drawn. `TextTruncate`: `None`, `AtEnd` (ellipsis at a word boundary), `SplitWord`.
- `LineHeight` 1.0 to 3.0, default 1.0. `TextXAlignment`, `TextYAlignment`. `TextDirection`: `Auto`, `LeftToRight`, `RightToLeft`.
- Read-only: `TextBounds` (pixels the text needs), `TextFits`, `ContentText` (text with rich text tags removed), `LocalizedText`.
- `MaxVisibleGraphemes`: -1 shows all; layout is computed for the full string, so a typewriter does not reflow.
- `RichText = true` enables tags: `<b>`, `<i>`, `<u>`, `<s>`, `<br/>`, `<uppercase>`/`<uc>`, `<smallcaps>`/`<sc>`, `<mark color= transparency=>`, `<font color= size= face= family= weight= transparency=>`, `<stroke color= thickness= transparency= joins= sizing=>`, comments `<!-- -->`. Escapes: `&lt; &gt; &quot; &apos; &amp;`. Localisation strips tags.
- Measuring: `TextService:GetTextSize(text, size, Enum.Font, frameSize)` (no yield, enum fonts only) or `TextService:GetTextBoundsAsync(params)` with a `GetTextBoundsParams` (`Text`, `Font`, `Size`, `Width`, `RichText`); it yields if the font is not loaded, so wrap in pcall.
- Player-written text shown to others must be filtered **on the server**: `TextService:FilterStringAsync(text, fromUserId)` then `:GetNonChatStringForBroadcastAsync()` or `:GetNonChatStringForUserAsync(toUserId)`. If filtering throws, show nothing; do not retry.

## How to do it
```lua
-- client: label with safe scaling, and a typewriter
local function styleLabel(label: TextLabel, minPx: number, maxPx: number)
	label.FontFace = Font.fromName("FredokaOne")
	label.TextScaled = true
	local limit = Instance.new("UITextSizeConstraint")
	limit.MinTextSize = minPx
	limit.MaxTextSize = maxPx
	limit.Parent = label
end

local function typewrite(label: TextLabel, text: string, perChar: number)
	label.Text = text -- with RichText on, tags are not counted as graphemes
	label.MaxVisibleGraphemes = 0
	local shown = 0
	for _ in utf8.graphemes(label.ContentText) do
		shown += 1
		label.MaxVisibleGraphemes = shown
		task.wait(perChar) -- 0.03 is a starting value
	end
	label.MaxVisibleGraphemes = -1
end
```
```lua
-- Script in ServerScriptService: filter a pet name before anyone sees it
local TextService = game:GetService("TextService")

local function filterForAll(player: Player, raw: string): string?
	local ok, result = pcall(function()
		return TextService:FilterStringAsync(raw, player.UserId)
			:GetNonChatStringForBroadcastAsync()
	end)
	return if ok then result else nil
end
```

## Corrections for Tools/ui_build.py
- `o.Font = Enum.Font.FredokaOne` uses the legacy enum and hardcodes one font. Emit `o.FontFace = Font.fromName(<style font>)` from the spec or style.
- `TextScaled = true` is emitted with no `UITextSizeConstraint`; add min and max from the type scale in Guide - Typography and number formatting (planned).
- Text outline is emitted as `TextStrokeTransparency = 0`; the docs warn against UIGradient on objects with a text stroke, and it is a thin fixed outline. Emit a child `UIStroke` instead, see [[Reference - UIStroke UIGradient UICorner details]].

## Pitfalls
- Filtering per keystroke yields and is wrong; filter after submit, server side, and re-filter stored text when it is shown again.
- `GetTextSize` cannot measure fonts outside `Enum.Font`.
- Rich text user input: escape `<` and `&` or players inject tags.
- Updating `Text` every frame re-shapes glyphs; see Reference - UI performance (planned).

## Verify in Studio
Not run. Check that `utf8.graphemes(label.ContentText)` counts match what `MaxVisibleGraphemes` expects for emoji and rich text.

Related: Guide - Typography and number formatting (planned), Guide - UI accessibility and localisation (planned), [[Secure remotes checklist]]
