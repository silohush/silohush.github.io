---
title: Recipe - Toasts notifications and modal dialogs
type: recipe
region: ui
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/StarterGui.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GuiService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/GuiButton.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/CanvasGroup.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [toast, notification, dialog, modal, confirm, brain/ui]
---
# Recipe - Toasts notifications and modal dialogs

**Use when:** telling the player something happened (toast) or asking before something irreversible (dialog).

## Key facts
- Built in: `StarterGui:SetCore("SendNotification", { Title, Text, Icon, Duration, Button1, Button2, Callback })` shows the Roblox-styled notification at the bottom-right. `Duration` defaults to 5 s, `Callback` is a BindableFunction. `SetCore` errors until the core scripts have registered it, so retry in a pcall. Good for prototypes; it cannot be restyled.
- `GuiService:SendNotification(dictionary)` also exists in the dump, with a different dictionary; not used here.
- A custom toast is a non-interactive frame: keep `Active = false` so it never blocks touches.
- A dialog must block what is behind it. A full-screen `TextButton` backdrop with `Active = true` absorbs clicks; `GuiButton.Modal = true` on a visible button also frees the mouse in first person.
- Gamepad focus must move into the dialog and be trapped there; restore the previous `GuiService.SelectedObject` on close. See [[Reference - Gamepad and keyboard UI navigation]].

## Values (starting values)
| Item | Value |
|---|---|
| Toast position | bottom-centre, 96 px above the bottom edge on touch (clear of the jump button row), 24 px on desktop |
| Toast size | 300 to 380 px wide, AutomaticSize Y, 12 px padding, 2 lines max |
| Toast time | 2.5 s + 0.05 s per character, cap 6 s |
| Visible at once | 3; older ones are dropped, identical text merges into "x2" |
| Dialog size | 420 x 220 max, 0.9 of width on phones |
| Dialog buttons | 2 at most; confirm on the right, cancel on the left; 48 px tall; destructive confirm in red |
| Default focus | the safe choice (Cancel) for destructive dialogs |
| Layers | dialogs DisplayOrder 20, toasts 30 |

## Code
ModuleScript `ReplicatedStorage/UI/Notify` (client). `holder` is a Frame with a bottom-aligned vertical UIListLayout (6 px); `template` is a CanvasGroup with a `Label` TextLabel.
```lua
local GuiService = game:GetService("GuiService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Notify = {}
local holder: Frame, template: CanvasGroup
local live: { { gui: CanvasGroup, text: string, count: number, token: number } } = {}
local MAX = 3

function Notify.init(toastHolder: Frame, toastTemplate: CanvasGroup)
	holder, template = toastHolder, toastTemplate
end

local function dismiss(entry)
	local i = table.find(live, entry)
	if not i then return end
	table.remove(live, i)
	local fade = TweenService:Create(entry.gui, TweenInfo.new(0.2), { GroupTransparency = 1 })
	fade.Completed:Once(function() entry.gui:Destroy() end)
	fade:Play()
end

local function arm(entry)
	entry.token += 1
	local token = entry.token
	local shown = entry.text .. (if entry.count > 1 then "  x" .. entry.count else "")
	(entry.gui :: any).Label.Text = shown
	task.delay(math.min(2.5 + 0.05 * #entry.text, 6), function()
		if entry.token == token then dismiss(entry) end
	end)
end

function Notify.toast(text: string, color: Color3?)
	for _, entry in live do
		if entry.text == text then
			entry.count += 1
			arm(entry)
			return
		end
	end
	if #live >= MAX then dismiss(live[1]) end
	local gui = template:Clone()
	gui.Active = false
	gui.GroupTransparency = 1
	if color then (gui :: any).Label.TextColor3 = color end
	gui.LayoutOrder = os.clock() * 100
	gui.Parent = holder
	local entry = { gui = gui, text = text, count = 1, token = 0 }
	table.insert(live, entry)
	arm(entry)
	TweenService:Create(gui, TweenInfo.new(0.15), { GroupTransparency = 0 }):Play()
end

-- dialog: a ScreenGui with Backdrop (TextButton, full screen) > Box > Title, Body, Cancel, Confirm
function Notify.confirm(dialog: ScreenGui, title: string, body: string, confirmText: string, onResult: (boolean) -> ())
	local backdrop = dialog:FindFirstChild("Backdrop") :: TextButton
	local box = backdrop:FindFirstChild("Box") :: any
	box.Title.Text, box.Body.Text, box.Confirm.Text = title, body, confirmText
	backdrop.Active = true
	backdrop.AutoButtonColor = false
	backdrop.Modal = true
	box.Active = true

	local previous = GuiService.SelectedObject
	local conns: { RBXScriptConnection } = {}
	local function finish(result: boolean)
		for _, c in conns do c:Disconnect() end
		dialog.Enabled = false
		GuiService.SelectedObject = previous
		onResult(result)
	end
	table.insert(conns, box.Confirm.Activated:Connect(function() finish(true) end))
	table.insert(conns, box.Cancel.Activated:Connect(function() finish(false) end))
	table.insert(conns, backdrop.Activated:Connect(function() finish(false) end))

	-- trap focus between the two buttons
	box.Cancel.NextSelectionRight, box.Confirm.NextSelectionLeft = box.Confirm, box.Cancel
	box.Cancel.NextSelectionLeft, box.Confirm.NextSelectionRight = box.Cancel, box.Confirm
	dialog.Enabled = true
	if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
		GuiService.SelectedObject = box.Cancel
	end
end

return Notify
```

## Rules
- Toast for results the player caused ("Saved", "Not enough coins"). Never for errors they must act on; use a dialog or inline text.
- Dialog only when the action destroys something or spends premium currency. The confirm label names the action ("Delete pet"), not "OK".
- Give Back (ButtonB, Escape is taken by the Roblox menu) the cancel result.
- Reward toasts carry the item icon and rarity colour; system toasts are neutral.

## Pitfalls
- Set `Box.Active = true`. Otherwise a click on empty space inside the box passes through to the backdrop button and closes the dialog.
- A toast spam loop (pickup x50) without merging fills the screen; merge as above.
- Forgetting to restore `SelectedObject` leaves gamepad players with no focus.
- `SetCore("SendNotification")` called in the first seconds can throw; retry up to about 10 times with a short wait.

## Verify in Studio
Not run. Check backdrop click blocking on touch, focus trap with a gamepad, and toast stacking order under a UIListLayout with `VerticalAlignment = Bottom`.

Related: [[Pattern - UI motion library]], [[Reference - Buttons and GuiButton input]], Reference - Core GUI control and PlayerGui replication (planned), Guide - UX rules for Roblox players (planned)
