---
title: Reference - Studio plugins from code
type: reference
region: studio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/plugins.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Plugin.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/PluginToolbar.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/DockWidgetPluginGui.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/datatypes/DockWidgetPluginGuiInfo.yaml, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [plugin, studio, tooling, automation, brain/studio]
---
# Reference - Studio plugins from code

**Use when:** a repeated Studio chore deserves a toolbar button or a docked panel instead of a command bar paste.

## Key facts
- A plugin is a Script (with child modules) that Studio runs with plugin security. The global `plugin` is the `Plugin` object. It runs in Edit mode and again in each test data model unless you return early (recall).
- Toolbar: `plugin:CreateToolbar(name)` then `toolbar:CreateButton(buttonId, tooltip, iconname, text?)` returns a `PluginToolbarButton` with the `Click` event, `SetActive(bool)`, `Enabled`, and `ClickableWhenViewportHidden`.
- Panel: `plugin:CreateDockWidgetPluginGuiAsync(pluginGuiId, info)` yields and returns a `DockWidgetPluginGui`. The older `CreateDockWidgetPluginGui` is deprecated.
- `DockWidgetPluginGuiInfo.new(initialDockState, initialEnabled, overrideSavedEnabled, floatingXSize, floatingYSize, minWidth, minHeight)`. Defaults: `Enum.InitialDockState.Right`, false, false, 0, 0, 0, 0. Dock states: Top, Bottom, Left, Right, Float.
- The widget is a LayerCollector: parent normal GUI objects to it, toggle `widget.Enabled`, set `widget.Title`, handle the close button with `widget:BindToClose(fn)`.
- Persistent settings per plugin: `plugin:GetSetting(key)` and `plugin:SetSetting(key, value)`.
- Clean-up signal: `plugin.Unloading`. Mouse tools: `plugin:Activate(exclusiveMouse)`, `plugin:GetMouse()`, `plugin.Deactivation`.
- Edits must be wrapped in a `ChangeHistoryService` recording to be undoable. Only one recording per plugin can be open at a time.
- Opening a script from a plugin: `ScriptEditorService:OpenScriptDocumentAsync(script)`; `Plugin:OpenScript` is deprecated.
- `RunService:IsEdit()` and `RunService:IsRunning()` tell the plugin which data model it is in.

## Steps: develop a local plugin
1. Studio settings, Studio section: enable "Plugin Debugging Enabled". This shows `PluginDebugService` in the Explorer.
2. Write the Script in ServerStorage, select it, Plugins menu, "Save as Local Plugin".
3. Delete the original in ServerStorage and edit the copy that appears under `PluginDebugService`.
4. Right-click it, "Save and Reload Plugin" after each change.
5. To share it: Plugins menu, "Publish as Plugin".

## Code
```lua
-- Script saved as a local plugin. Adds a toolbar button and a small panel
-- that anchors every part in the current selection as one undo step.
local ChangeHistoryService = game:GetService("ChangeHistoryService")
local RunService = game:GetService("RunService")
local Selection = game:GetService("Selection")

if not RunService:IsEdit() then
	return -- do nothing inside playtests
end

local toolbar = plugin:CreateToolbar("Vault Tools")
local button = toolbar:CreateButton("VaultAnchor", "Show the anchor panel", "", "Anchor")
button.ClickableWhenViewportHidden = true

local info = DockWidgetPluginGuiInfo.new(Enum.InitialDockState.Right, false, false, 240, 120, 200, 80)
local widget = plugin:CreateDockWidgetPluginGuiAsync("VaultAnchorPanel", info)
widget.Title = "Anchor tools"

local run = Instance.new("TextButton")
run.Size = UDim2.fromScale(1, 1)
run.Text = "Anchor selection"
run.TextScaled = true
run.Parent = widget

local function anchorSelection()
	local id = ChangeHistoryService:TryBeginRecording("VaultAnchor", "Anchor selection")
	if not id then
		warn("Another recording is in progress")
		return
	end
	local changed = 0
	for _, inst in Selection:Get() do
		local parts = inst:GetDescendants()
		table.insert(parts, inst)
		for _, d in parts do
			if d:IsA("BasePart") and not d.Anchored then
				d.Anchored = true
				changed += 1
			end
		end
	end
	ChangeHistoryService:FinishRecording(id, Enum.FinishRecordingOperation.Commit)
	plugin:SetSetting("LastAnchorCount", changed)
	run.Text = string.format("Anchored %d parts", changed)
end

run.Activated:Connect(anchorSelection)

button.Click:Connect(function()
	widget.Enabled = not widget.Enabled
	button:SetActive(widget.Enabled)
end)

widget:BindToClose(function()
	widget.Enabled = false
	button:SetActive(false)
end)

plugin.Unloading:Connect(function()
	widget:Destroy()
end)
```

## Pitfalls
- A recording left open (an error between begin and finish) blocks every later recording of the plugin. Wrap the work in `pcall` and finish with `Cancel` on failure; reloading the plugin does not cancel an open recording.
- Calling the deprecated `CreateDockWidgetPluginGui`, or creating a second widget with the same id.
- Forgetting the Edit-mode guard: the plugin then also runs in every test session and can edit the temporary test copy.
- Plugins can read and change the whole place and call HTTP with permission. Install only reviewed plugins; a third-party plugin is an attack surface.
- `plugin` is nil in ModuleScripts (recall); pass it in from the main Script.
- Button ids and widget ids must stay stable or saved layouts and shortcuts are lost.

## Verify in Studio
Nothing here has been run. On first use check that the button appears, the panel docks right, and one Ctrl+Z reverts the anchoring.

Related: [[Recipe - Command bar one-shot scripts]], [[Reference - Roblox Studio MCP server]], [[Workflow - API lookup and Luau name check]]
