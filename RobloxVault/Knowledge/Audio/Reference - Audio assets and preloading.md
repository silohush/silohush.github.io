---
title: Reference - Audio assets and preloading
type: reference
region: audio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/audio/assets.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/projects/assets/privacy.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/ContentProvider.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/AssetFetchStatus.yaml]
tags: [audio, assets, upload, preload, reference, brain/audio]
---
# Reference - Audio assets and preloading

**Use when:** you prepare files for upload, plan how many uploads a sound set needs, share audio between experiences, or preload sounds on the client.

## Key facts
Import requirements (Audio assets guide):
- Format: `.mp3`, `.ogg`, `.wav` or `.flac`, a single track.
- Under 20 MB and under 7 minutes.
- Sample rate 48 kHz or lower.
- Channels: mono, stereo, 3.0 or 5.1.
- You must hold the rights, and the content must follow the Community Standards and Terms of Use.
- Studio transcodes every import. A rejected file usually has a bad header or frames; re-export it from a current tool.

Quota: 2,000 free audio uploads per 30 days for ID-verified accounts, 100 for unverified accounts.

Import routes: Asset Manager in Studio (Import), Creator Dashboard (Development Items, Audio, Upload Asset), or Open Cloud `POST https://apis.roblox.com/assets/v1/assets` with `assetType` "Audio" and an API key. All need the owner's account; this vault does not upload.

Moderation and privacy:
- A new upload sits in the moderation queue and is visible only to the uploader until it passes.
- Uploaded audio is private. Only the owner can use it until they grant permission to specific friends or experiences. An experience without permission fails to load the asset and prints an error in the Output window.
- The account-level Asset Privacy toggle covers images, decals and meshes only. It does not change audio.
- A permission granted to an experience cannot be revoked.
- Roblox classifies each upload as a sound effect or a song. Songs that meet the eligibility rules can be listed on the experience details page.
- The Creator Store audio catalogue is free to use in any experience.

Preloading:
- `ContentProvider:PreloadAsync(instances, callback?)` yields until every asset referenced by the listed instances has been requested and resolved. The callback receives the content string and an `Enum.AssetFetchStatus` (`Success`, `Failure`, `None`, `Loading`, `TimedOut`). It does not error on a failed asset.
- A `Sound` also loads on its own once it has a `SoundId` and a parent in the data model; `IsLoaded` and `Loaded` report it. `AudioPlayer` loads when `Asset` is set if `AutoLoad` is true, otherwise on first play; `IsReady` reports it.
- Do not build a loading bar from `ContentProvider.RequestQueueSize`; count callbacks instead.

## Code
LocalScript in ReplicatedFirst. Preloads the short, latency-critical sounds only.
```lua
local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CRITICAL = { "UI", "Combat", "Footsteps" } -- folders of Sound templates

local list = {}
for _, name in CRITICAL do
	local folder = ReplicatedStorage:WaitForChild("Sounds"):WaitForChild(name)
	for _, item in folder:GetDescendants() do
		if item:IsA("Sound") then
			table.insert(list, item)
		end
	end
end

local done, failed = 0, 0
ContentProvider:PreloadAsync(list, function(contentId: string, status: Enum.AssetFetchStatus)
	done += 1
	if status ~= Enum.AssetFetchStatus.Success then
		failed += 1
		warn("audio preload failed", contentId, status.Name)
	end
end)
print(`audio preload: {done} requested, {failed} failed`)
```

## Pitfalls
- A sound that is not loaded when `Play()` is called starts late. That is why hit sounds, UI clicks and footsteps are preloaded and long music is not.
- `PreloadAsync` yields. Call it in its own thread (`task.spawn`) if the rest of the loading flow must continue.
- A sound that works in Studio and is silent in the live game is usually a permission problem: the experience (or the group that owns it) was not granted use of an asset uploaded by a personal account. Upload under the same creator that owns the experience.
- Each variant is one upload. A set of 6 footsteps on 8 surfaces is 48 uploads; budget against the quota and prefer `PlaybackSpeed` variation (see [[Technique - Sound variation without more assets]]).
- Trim silence from the head of every one-shot before upload; the engine cannot remove it and it reads as input lag.

## Verify in Studio
Not run. On first use confirm: a group-owned experience can load a group-uploaded sound in a live server, and the preload callback count matches the list length.

Related: [[Workflow - Audio synthesis]], Checklist - Audio performance and accessibility (planned), [[Reference - Sound instance]]
