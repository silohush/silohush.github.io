---
title: Recipe - Tool and weapon holds
type: recipe
region: animation
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/AnimationPriority.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnimationTrack.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Tool.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/IKControl.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/avatar/character-bodies/specifications.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/CurveAnimation.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [tool, weapon, hold, upper-body, override, brain/animation]
---
# Recipe - Tool and weapon holds

**Use when:** a character must hold a sword, gun, torch or tray while the legs keep walking.

## Key facts
- Priority is resolved **per joint**. A higher-priority track only overrides the joints it keys; unkeyed joints keep showing lower-priority tracks. An upper-body hold is therefore just a clip that keys arms (and maybe spine) at `Action` priority, looped.
- Default locomotion plays at `Core`; a custom walk at `Movement`. Both stay visible on the legs under an `Action` hold.
- `Tool` events: `Equipped(mouse)`, `Unequipped()`, `Activated()`, `Deactivated()`. `Tool.Grip` (CFrame) positions the Handle in the hand; `Tool.RequiresHandle` decides whether a part named Handle is needed.
- Avatar spec: grip attachments on the hands are imported from `RightGrip_Att` / `LeftGrip_Att`, oriented perpendicular to the lower arm (pointing forward in I-pose).
- `IKControl` can pin the off hand to an attachment on the weapon so one hold clip fits many weapons.
- Angles below are starting values in the vault axis convention.

## Values
Which joints to key:
| Hold | Key these | Leave unkeyed |
|---|---|---|
| One-hand tool, sword at side | RightUpperArm, RightLowerArm, RightHand | everything else |
| Raised torch, pistol aim | right arm chain, UpperTorso (small twist) | legs, LowerTorso, left arm, Head |
| Two-hand rifle or greatsword | both arm chains, UpperTorso | legs, LowerTorso, Head |
| Carry box in front | both arm chains | torso and below |
| Shield up | left arm chain | right arm free for attack clips |

Example poses (degrees): sword at side: RightUpperArm X +20, Z +10; RightLowerArm X +35; RightHand X -10. Pistol aim: RightUpperArm X +85; RightLowerArm X +5; UpperTorso Y -10. Rifle: RightUpperArm X +50, Y -20; RightLowerArm X +80; LeftUpperArm X +70, Y +35; LeftLowerArm X +40; UpperTorso Y -15.

Layer order: hold at `Action`, weapon attacks at `Action2` (they may key the whole body), reload or inspect at `Action2` keyed on arms only, hit reactions at `Action3`.

## How to do it
1. In the Animation Editor pose only the joints from the table. Do not touch other parts: a track that exists with a key, even at the rest pose, overrides lower priorities for that joint. Delete stray tracks before publishing.
2. Make it a loop with a tiny breathing drift (1 to 2 degrees over 2 to 3 s) so the arm is not frozen. Copy the first keyframe to the end. Set priority Action.
3. Play it on equip, stop it on unequip. LocalScript inside the Tool:

```lua
local tool = script.Parent
local holdAnimation = Instance.new("Animation")
holdAnimation.AnimationId = "rbxassetid://0"

local holdTrack: AnimationTrack? = nil

tool.Equipped:Connect(function()
	local character = tool.Parent
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
	if not animator then return end
	local track = animator:LoadAnimation(holdAnimation)
	track.Priority = Enum.AnimationPriority.Action
	track.Looped = true
	track:Play(0.15)
	holdTrack = track
end)

tool.Unequipped:Connect(function()
	if holdTrack then
		holdTrack:Stop(0.15)
		holdTrack:Destroy()
		holdTrack = nil
	end
end)
```
4. Two-handed weapons: add an Attachment named `OffHandGrip` on the weapon and an `IKControl` (Type Transform or Position, EndEffector LeftHand, ChainRoot LeftUpperArm, Target the attachment) under the Humanoid; enable it while equipped. See [[Reference - IKControl]].
5. Aiming up and down: rotate the Waist joint procedurally on top of the hold ([[Technique - Procedural joint animation in code]]).

## Pitfalls
- `Tools/anim_pose.py` currently writes poses for all 15 parts, so its clips override the legs too. Until that is fixed, build hold clips in the editor or as a partial `CurveAnimation`.
- A walk clip that swings the arms hard makes a one-arm hold look lopsided: the free arm swings, the held arm is rigid. Add 20 to 30 percent of the walk swing into the hold loop or lower the walk's arm amplitude.
- If the hold keys UpperTorso, the walk's torso twist disappears. Key the torso only when the pose needs it.
- The default `Animate` script plays its own tool animation when a Tool with a Handle is equipped (recall: `toolnone`); your `Action` hold overrides it on the keyed joints only.
- Loading a new track on every equip leaks tracks unless the old one is destroyed, as above.
- Weapon held in the left hand: the default Tool weld uses the right hand (recall). Weld manually for left-hand or back-mounted items.

## Verify in Studio
Not run. Equip while walking and check that the legs keep cycling; check that a pose key at rest on a leg track does block the walk (to confirm the stray-track rule); test the IK off-hand at extreme aim angles.

Related: [[Reference - Animation priority, weight and blending]], [[Reference - IKControl]], [[Recipe - Melee attack timing]], [[Reference - KeyframeSequence, Keyframe and Pose API]]
