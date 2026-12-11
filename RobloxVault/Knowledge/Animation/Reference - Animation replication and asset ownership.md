---
title: Reference - Animation replication and asset ownership
type: reference
region: animation
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Animator.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Animation.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnimationController.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/projects/assets/privacy.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/animation/editor.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/animation/using.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/physics/network-ownership.md, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [replication, animator, ownership, permissions, npc, brain/animation]
---
# Reference - Animation replication and asset ownership

**Use when:** deciding which side loads and plays a track, or an animation plays in Studio but not in the live game.

## Key facts
- All replication goes through the `Animator`. Transforms are not sent; each machine evaluates the tracks it was told about.
- **Player characters**: if the Animator is under the Humanoid or AnimationController of a player's `Character`, tracks started on **that player's client** replicate to the server and to other clients.
- **Everything else** (NPCs, props, creatures): load and play on the **server** to replicate.
- The Animator must be **created on the server** (or exist in the place file). A locally created Animator never replicates its tracks. This is also the way to get deliberately local-only animation.
- `Animator:LoadAnimation` called by a client that has network ownership of the model also loads the animation on the server (docs wording). Ownership of an NPC can be given with `BasePart:SetNetworkOwner(player)` from the server.
- The Animator must be a descendant of Workspace before `LoadAnimation`, otherwise it errors.
- `Humanoid:LoadAnimation`, `AnimationController:LoadAnimation` and their `GetPlayingAnimationTracks` / `AnimationPlayed` are deprecated. Use the Animator's members.
- `LoadAnimation` always makes a **new** track. To find an existing one use `Animator:GetTrackByAnimationId(id)` (nil if none).
- `Animator.AnimationPlayed(track)` fires for every `Play` on tracks owned by that Animator.
- Rigs without a Humanoid need an `AnimationController` holding an `Animator`.

### Asset permission
- Animations are not covered by the Asset Privacy switch; they have their own creation default and behave as restricted assets.
- Your own assets always work in your own published experiences.
- For a **group** experience, publish the animation with the group as Creator (Animation Editor, Publish to Roblox, Creator field).
- Any other case needs a grant: Creator Dashboard, Development Items, Animations, the asset, Permissions, then add collaborators or experiences. A grant to an experience is **permanent**.
- Without permission the animation does not play at runtime and the Output window shows a clickable error.
- Roblox-owned default and catalog animation ids work everywhere (recall).

## How to do it
| Subject | Who calls LoadAnimation and Play | Script |
|---|---|---|
| Local player's character | that client | LocalScript in StarterCharacterScripts |
| Another player's character | nobody locally; it arrives by replication | - |
| NPC everyone must see | server | Script inside the NPC or ServerScriptService |
| Cosmetic crowd, pets, first-person arms | each client, on an Animator it created | LocalScript |

Server NPC (Script, parented to the NPC model in Workspace):
```lua
local npc = script.Parent
local humanoid = npc:WaitForChild("Humanoid")
local animator = humanoid:FindFirstChildOfClass("Animator")
if not animator then
	animator = Instance.new("Animator")
	animator.Parent = humanoid -- created on the server, so it replicates
end

local animation = Instance.new("Animation")
animation.AnimationId = "rbxassetid://0" -- owned by the experience owner
local track = animator:LoadAnimation(animation)
track.Looped = true
track:Play()
```

## Pitfalls
- Playing a player's animation from the server does not behave like playing it from the owning client; keep player tracks on the client.
- Exploiters can play any animation they can load on their own character and it replicates. Never treat "track X is playing" as proof of a legal action.
- Clips saved by the editor live in ServerStorage (`AnimSaves` holds an ObjectValue); clients cannot see them. Publish and use the asset id.
- Works in Studio, silent in game: almost always the asset belongs to a different creator than the experience.
- `track.TimePosition`, `Speed`, `WeightCurrent` and `IsPlaying` are not replicated properties; read them on the machine that plays the track.
- Markers fire where the track object lives. See the events note.

## Verify in Studio
Not run. Use a 2-player local server test: play from the client and confirm the second client sees it; create an Animator locally and confirm the second client does not; test an animation owned by another account to see the exact error text.

Related: [[AnimationTrack and Animator - reference]], [[Reference - Animation events and track signals]], Reference - Animation performance and memory (planned), [[Animation Editor and publishing - reference]]
