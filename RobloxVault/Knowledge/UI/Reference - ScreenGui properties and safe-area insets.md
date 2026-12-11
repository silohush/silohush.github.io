---
title: Reference - ScreenGui properties and safe-area insets
type: reference
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ScreenGui.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/LayerCollector.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/ScreenInsets.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/SafeAreaCompatibility.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GuiService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/ui/on-screen-containers.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/includes/ui/screen-insets.md]
tags: [screengui, safe-area, insets, topbar, displayorder, brain/ui]
---
# Reference - ScreenGui properties and safe-area insets

**Use when:** creating any ScreenGui, or when UI sits under the notch or the Roblox top bar.

## Key facts
| Property | Default | Meaning |
|---|---|---|
| `Enabled` | true | false stops rendering, input and updates for the whole container |
| `ResetOnSpawn` | true | false, and a direct child of StarterGui, clones once and survives respawn |
| `ZIndexBehavior` | `Sibling` (docs) | Sibling: children always above parents, ZIndex orders siblings only. `Global`: ZIndex sorts all descendants |
| `DisplayOrder` | 0 (recall) | higher draws on top of other ScreenGuis |
| `ScreenInsets` | `CoreUISafeInsets` | which safe area the contents live in |
| `IgnoreGuiInset` | false | legacy switch: setting true while insets are CoreUISafeInsets changes ScreenInsets to DeviceSafeInsets |
| `SafeAreaCompatibility` | `FullscreenExtension` | auto-extends the background of fullscreen objects past the safe area; docs say avoid for new work |
| `ClipToDeviceSafeArea` | true | clips descendants to the device safe area; ignored when ScreenInsets is None |

`Enum.ScreenInsets`: `None` (0) full screen, only for non-interactive backgrounds; `DeviceSafeInsets` (1) clear of notch and cutouts but not of the top bar; `CoreUISafeInsets` (2) clear of notch and top bar, recommended for interactive UI; `TopbarSafeInsets` (3) the free strip inside the top bar, width changes at runtime.

`GuiService`:
- `:GetGuiInset()` returns two Vector2 (top-left, bottom-right inset in pixels); it only applies to guis with IgnoreGuiInset false.
- `:GetInsetArea(Enum.ScreenInsets.X)` returns a Rect relative to the CoreUISafeInsets area. The docs' phone example for `None` is `-59, -58, 792, 334`: 59 px of notch on the left, 58 px of top bar.
- `.TopbarInset` (Rect, read-only) is the unoccupied top-bar area; it changes with health, SetCoreGuiEnabled and Roblox UI, so listen with `GetPropertyChangedSignal("TopbarInset")`.
- `UserInputService:GetMouseLocation()` ignores insets; subtract the top-left inset before comparing with positions inside an inset gui.
- Top bar height: 58 px in the docs example above; the older `SetCore("TopbarEnabled")` text still says 36. Never hardcode, query.

## How to do it
One ScreenGui per layer (starting values for DisplayOrder): backdrop -10 (`ScreenInsets = None`), HUD 0, menus 10, dialogs 20, toasts 30, loading 100.
```lua
-- ModuleScript in ReplicatedStorage, required by client code
local Players = game:GetService("Players")

local Layers = {}

function Layers.make(name: string, order: number, fullBleed: boolean?): ScreenGui
	local gui = Instance.new("ScreenGui")
	gui.Name = name
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.DisplayOrder = order
	gui.ScreenInsets = if fullBleed then Enum.ScreenInsets.None else Enum.ScreenInsets.CoreUISafeInsets
	gui.SafeAreaCompatibility = Enum.SafeAreaCompatibility.None
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	return gui
end

return Layers
```

## Corrections for Tools/ui_build.py
- It sets `ScreenInsets = DeviceSafeInsets`. That gives no inset for the top bar, so a close button at the top of a panel can sit under the Roblox menu and chat buttons. Use `CoreUISafeInsets` for the interactive gui, and a second gui with `None` for the dimmer or wallpaper.
- The spec's phone `safe` is `[47, 47, 0, 21]` (top 0). With CoreUISafeInsets the engine already removes the top bar, so root elements should be resolved against that area; with any other inset mode add a top value from `GetGuiInset()` (about 58).
- `ZIndex = index + 1` on every element is harmless under Sibling but only orders siblings; do not expect it to lift a child above another panel.
- The mock multiplies radius, stroke and text size by `W / 1280`; the Luau writes fixed pixels. Either emit a UIScale (see [[Reference - UDim2 scale offset and responsive layout]]) or stop scaling the mock.
- `wraps` in the spec is never emitted as `TextWrapped`.

## Pitfalls
- A ScreenGui inside a Folder in StarterGui always resets on spawn, whatever ResetOnSpawn says.
- `Instance.new("ScreenGui")` from a script may still default to Global ZIndexBehavior (recall); set it explicitly.
- FullscreenExtension stretches a fullscreen ImageLabel; set compatibility None and add an explicit backdrop gui.

## Verify in Studio
Not run. Print `GuiService:GetGuiInset()` and `GetInsetArea` for each enum on a notched phone profile and on console.

Related: Reference - Core GUI control and PlayerGui replication (planned), [[Guide - Mobile-first UI rules]], [[Workflow - UI build]], [[Workflow - UI spec check]]
