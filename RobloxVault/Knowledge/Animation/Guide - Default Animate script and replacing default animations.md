---
title: Guide - Default Animate script and replacing default animations
type: guide
region: animation
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/animation/using.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/animation/editor.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/HumanoidDescription.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Humanoid.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/AnimationPriority.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/animation/graph-editor.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [animate-script, locomotion, humanoiddescription, defaults, brain/animation]
---
# Guide - Default Animate script and replacing default animations

**Use when:** changing walk, run, idle, jump, fall, climb or swim on player characters without writing a controller.

## Key facts
- Every spawned character gets a script named `Animate`. It holds one value object per state, each with child `Animation` objects:

| State | Path under Animate |
|---|---|
| Run | `run.RunAnim` |
| Walk | `walk.WalkAnim` |
| Jump | `jump.JumpAnim` |
| Idle | `idle.Animation1`, `idle.Animation2` |
| Fall | `fall.FallAnim` |
| Swim | `swim.Swim` |
| Swim idle | `swimidle.SwimIdle` |
| Climb | `climb.ClimbAnim` |

- Variants: when a state has several Animations, one is picked at random with chance `Weight.Value / sum of weights` (each Animation has a child `Weight` value).
- Default and catalog animations play at **Core** priority, the lowest. Any game track at Idle or above overrides them joint by joint.
- A clip meant to replace a default **run or jump** must have its final keyframe renamed `End` (case-sensitive) before publishing.
- `HumanoidDescription` has `IdleAnimation`, `WalkAnimation`, `RunAnimation`, `JumpAnimation`, `FallAnimation`, `ClimbAnimation`, `SwimAnimation` and `MoodAnimation` (all int64, default 0) plus `StaticFacialAnimation`. They take effect through `Humanoid:ApplyDescriptionAsync(description)` (yields; `ApplyDescription` is deprecated).
- Emotes: `Humanoid:PlayEmoteAsync(emoteName)` (yields, returns boolean; `PlayEmote` is deprecated).
- The default walk id is 507777826 and wave is 507770239 (both appear in the docs). Other default ids are recall only: idle 507766666 and 507766951, run 507767714, jump 507765000, fall 507767968, climb 507765644.
- The Animation Graph Editor can generate its own `Animate` hierarchy (ModuleScript plus RunClient / RunServer) that replaces this script.

## Steps
Option A, swap ids at spawn. Script in ServerScriptService:
```lua
local Players = game:GetService("Players")

local REPLACEMENTS = {
	run = {RunAnim = "rbxassetid://0"},
	walk = {WalkAnim = "rbxassetid://0"},
	idle = {Animation1 = "rbxassetid://0", Animation2 = "rbxassetid://0"},
}
local IDLE_WEIGHTS = {Animation1 = 9, Animation2 = 1}

local function onCharacter(character: Model)
	local humanoid = character:WaitForChild("Humanoid") :: Humanoid
	local animator = humanoid:WaitForChild("Animator") :: Animator
	local animate = character:WaitForChild("Animate")

	for stateName, anims in REPLACEMENTS do
		local state = animate:WaitForChild(stateName)
		for animName, id in anims do
			local animation = state:WaitForChild(animName) :: Animation
			animation.AnimationId = id
		end
	end
	for animName, weight in IDLE_WEIGHTS do
		local weightValue = animate.idle[animName]:FindFirstChild("Weight")
		if weightValue then
			weightValue.Value = weight
		end
	end
	-- drop tracks that already started with the old ids
	for _, track in animator:GetPlayingAnimationTracks() do
		track:Stop(0)
	end
end

Players.PlayerAdded:Connect(function(player)
	player.CharacterAppearanceLoaded:Connect(onCharacter)
end)
```
Option B, through the description (also server side):
```lua
local function applyRun(humanoid: Humanoid, catalogAnimationId: number)
	local description = humanoid:GetAppliedDescription()
	description.RunAnimation = catalogAnimationId
	humanoid:ApplyDescriptionAsync(description)
end
```
Option C, replace the script: copy `Animate` from a running character into `StarterPlayer.StarterCharacterScripts` and edit it; a script there with the same name is used instead of the default (recall). Use this to remove the default system completely when a custom controller takes over.

## Pitfalls
- Changing ids after the character has been moving leaves old tracks playing until stopped; do it on `CharacterAppearanceLoaded` as shown.
- R15 clips do not play on R6 rigs and the reverse.
- Whether the description properties expect the catalog item id or the raw animation id is not stated on the pages read (recall: the catalog asset id). Test one before building on it.
- Replacement clips must be owned by the experience owner or be Roblox catalog animations.
- Forgetting `End` on a run or jump replacement.
- A custom controller playing at Idle or above hides the default animations but they keep evaluating; remove `Animate` if you do not need it.
- The default script decides walk versus run from humanoid speed; the exact thresholds are internal (read the script in a running character).

## Verify in Studio
Not run. Print the children of a live character's `Animate` to confirm the names above and find the remaining states (sit, tool, emotes); confirm Option C by placing an empty LocalScript named `Animate`.

Related: [[Animation Editor and publishing - reference]], Pattern - Animation controller module (planned), [[Reference - Animation priority, weight and blending]], [[Reference - Animation replication and asset ownership]]
