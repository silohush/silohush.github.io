---
title: Reference - AnimationClipProvider and runtime clips
type: reference
region: animation
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AnimationClipProvider.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AssetService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/AnimationClipFromVideoStatus.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/MarkerCurve.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/KeyframeSequenceProvider.yaml, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [animationclipprovider, clip, markers, video, runtime, brain/animation]
---
# Reference - AnimationClipProvider and runtime clips

**Use when:** code must read a published clip's keyframes or markers, preview an unpublished clip in Studio, or turn a player's video into a clip.

## Key facts
- `AnimationClipProvider` is a service (`game:GetService("AnimationClipProvider")`). It replaces the deprecated `KeyframeSequenceProvider`.
- `GetAnimationClipAsync(assetId: ContentId) -> AnimationClip` yields and can fail. It returns a `KeyframeSequence` or a `CurveAnimation`, whichever the asset holds. Pass the same string as `Animation.AnimationId`.
- `GetAnimationClip` and `GetAnimationClipById` are deprecated (plugin security, can freeze). Use the Async method.
- `RegisterAnimationClip(clip) -> ContentId` returns a temporary hash id; `RegisterActiveAnimationClip(clip)` returns an `active://` URL. Both ids work only in Studio. A live game needs an uploaded asset.
- `GetAnimationsAsync(userId)` yields and returns an `InventoryPages` of animations owned by that user (`GetCurrentPage`, `IsFinished`, `AdvanceToNextPageAsync`). `GetAnimations` is deprecated.
- `GetClipEvaluatorAsync(assetId)` yields and returns a `ClipEvaluator` for sampling a clip. Its type page was not available when checked; treat its members as unknown.
- The `AnimatedImage` methods on the same service (`AddAnimatedImageClipAsync` and others) are for image sprite clips, not rigs.
- `AnimationClip` members shared by both clip types: `Loop`, `Priority`, `Length` (read-only; not shown on the docs page, present in the API dump).
- Video to clip at runtime: `AssetService:PromptImportAnimationClipFromVideoAsync(player, progressCallback)`. Server only, yields, the player must consent in a prompt. Returns `(Enum.AnimationClipFromVideoStatus, AnimationClip?)`. The callback receives status values while it works.
- `Enum.AnimationClipFromVideoStatus`: Initializing, Pending, Processing, Success, Cancelled, Timeout, ErrorGeneric, ErrorVideoTooLong, ErrorNoPersonDetected, ErrorVideoUnstable, ErrorMultiplePeople, ErrorUploadingVideo.

## Code
List a clip's markers and length. Script in ServerScriptService, or paste into the command bar.
```lua
local AnimationClipProvider = game:GetService("AnimationClipProvider")

local function describeClip(animationId: string)
	local ok, clip = pcall(function()
		return AnimationClipProvider:GetAnimationClipAsync(animationId)
	end)
	if not ok then
		warn("clip load failed", animationId, clip)
		return
	end
	print(clip.ClassName, "loop", clip.Loop, "priority", clip.Priority.Name)

	if clip:IsA("KeyframeSequence") then
		local keyframes = clip:GetKeyframes()
		table.sort(keyframes, function(a, b)
			return a.Time < b.Time
		end)
		print("keyframes", #keyframes, "length", keyframes[#keyframes].Time)
		for _, keyframe in keyframes do
			for _, marker in keyframe:GetMarkers() do
				print(string.format("%.3f  %s = %q", keyframe.Time, marker.Name, marker.Value))
			end
			if keyframe.Name ~= "Keyframe" then
				print(string.format("%.3f  keyframe name %s", keyframe.Time, keyframe.Name))
			end
		end
	else -- CurveAnimation
		for _, item in clip:GetDescendants() do
			if item:IsA("MarkerCurve") then
				for _, marker in item:GetMarkers() do
					for key, value in marker do -- one table per marker: its time and value
						print(item.Name, key, value)
					end
				end
			end
		end
	end
end

describeClip("rbxassetid://507777826") -- default R15 walk
```
Use this to build a table of hit-frame times on the server, so the server can validate client swing timing without playing the clip (see [[Recipe - Melee attack timing]]).

Video import (Script, server):
```lua
local AssetService = game:GetService("AssetService")

local function importFromVideo(player: Player): AnimationClip?
	local ok, status, clip = pcall(function()
		return AssetService:PromptImportAnimationClipFromVideoAsync(player, function(progress)
			print(player.Name, "video import", progress.Name)
		end)
	end)
	if ok and status == Enum.AnimationClipFromVideoStatus.Success then
		return clip
	end
	warn("video import ended:", if ok then status.Name else status)
	return nil
end
```

## Pitfalls
- `GetKeyframes` order is not promised; sort by `Time`.
- A downloaded clip is a copy. Editing it does not change the asset or any loaded track.
- Fetching a clip your game has no permission for fails the same way playing it does (see [[Reference - Animation replication and asset ownership]]).
- Temporary ids from Register calls silently fail outside Studio.
- The video status enum skips numbers; compare with enum items, not integers.
- Correction to older habits: `KeyframeSequenceProvider:RegisterKeyframeSequence` and `GetKeyframeSequenceAsync` belong to a deprecated service. Every use maps to a method on this service.
- A returned video clip exists only in memory on that server. How it can be played for other players or saved is not stated on the page read (unchecked).

## Verify in Studio
Not run. Run `describeClip` on a clip you own and on a catalog clip; compare marker times with the Animation Editor. Test the video prompt in a published test place with a short single-person video.

Related: [[Reference - KeyframeSequence, Keyframe and Pose API]], [[Reference - CurveAnimation and curve instances]], [[Pipeline - Video to animation]], [[Reference - Animation events and track signals]]
