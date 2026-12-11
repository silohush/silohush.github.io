---
title: Guide - Sound versus the Audio API
type: guide
region: audio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/audio/objects.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/sound/index.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SoundService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioPlayer.yaml, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [audio, audio-api, sound, migration, guide, brain/audio]
---
# Guide - Sound versus the Audio API

**Use when:** you start a project's audio layer or move an existing `Sound` setup to `AudioPlayer` and wires.

## Key facts
- The docs label `Sound`, `SoundGroup` and `SoundEffect` as legacy and discouraged in favour of the audio objects. They are not flagged deprecated in the API dump and still work.
- Both systems can run in one place. They do not share settings: `SoundService.AmbientReverb`, `DopplerScale`, `DistanceFactor`, `RolloffScale`, `VolumetricAudio` and `SetListener` affect `Sound` only.
- Mapping:

| Sound world | Audio API |
|---|---|
| `Sound` under SoundService (2D) | `AudioPlayer` wired to `AudioDeviceOutput` |
| `Sound` under a part or attachment (3D) | `AudioPlayer` wired to `AudioEmitter` on the part, plus an `AudioListener` wired to `AudioDeviceOutput` |
| `SoundId`, `Looped`, `Volume` (default 0.5) | `Asset`, `Looping`, `Volume` (default 1) |
| `RollOffMode`, min and max distance | `DistanceAttenuationMode` with `DistanceAttenuationBounds`, or a custom curve from `SetDistanceAttenuation` |
| `SoundGroup` | `AudioFader` used as a bus |
| `CompressorSoundEffect.SideChain` | a wire into the `Sidechain` pin of `AudioCompressor` |
| `IsLoaded`, `Loaded` | `IsReady` |
| `DidLoop` | `Looped` event |
| `Stopped` event | watch `IsPlaying` with `GetPropertyChangedSignal` |
| `SoundService:SetListener` | where the `AudioListener` is parented, or `DefaultListenerLocation` |
| `PlayLocalSound` | a client-created `AudioPlayer` |

What only the Audio API gives: occlusion, diffraction and reverb from geometry (acoustic simulation), angle attenuation (directional sources), per-listener hearing curves, interaction groups, scheduled sample-accurate `Play(atTime)`, analyzers, microphone input, text to speech, several emitters fed by one player, one effect shared by many players.

What only `Sound` gives: `PlayOnRemove`, `PlaybackLoudness` without extra objects, volumetric emission from a part, preset reverbs in one property, Doppler, far less setup for a simple one-shot.

## How to choose
1. New project, or anything needing occlusion, directional sources, voice routing or tight musical sync: Audio API.
2. Small game, jam or existing codebase built on `Sound` with a working manager: stay on `Sound`. The patterns in this folder ([[Pattern - Sound manager module]], [[Pattern - Music system]]) use `Sound` because the property set is fully documented with defaults.
3. Mixed is fine: music and UI on `Sound`, world emitters on the Audio API. Keep one volume-settings layer that drives both `SoundGroup.Volume` and the `AudioFader` buses.

## Migration steps
1. Set `SoundService.DefaultListenerLocation` to `Camera` or `Character` so the engine creates the listener, the `AudioDeviceOutput` and the wire between them.
2. Create one `AudioFader` per old `SoundGroup`, wire each to an `AudioDeviceOutput` (2D buses) and copy the group volume.
3. Replace each `Sound`: `AudioPlayer` with the same asset; multiply `Volume` so the level matches (old default 0.5, new default 1); for 3D add an `AudioEmitter` under the same parent and a wire.
4. Rebuild roll-off: `DistanceAttenuationMode = InverseTapered` with bounds equal to the old min and max is the closest match to an `InverseTapered` sound.
5. Replace `sound:Play()` on a one-shot with `player.TimePosition = 0; player:Play()`, because `AudioPlayer:Play()` resumes from the current position.
6. Replace effects with their `Audio*` classes wired in series between player and bus.
7. Built-in character sounds: `SoundService.CharacterSoundsUseNewApi` (set in Studio) switches them to the new objects.

## Pitfalls
- 3D routing for the Audio API through a bus is different: emitters feed the world, the listener feeds the output. To put a volume slider on all 3D sound, insert an `AudioFader` between the listener and the `AudioDeviceOutput`, or between each player and its emitter.
- Voice chat, when `VoiceChatService.UseAudioApi` is enabled, uses the same listener. A filter after the listener also filters voices.
- `AudioPlayer:Play()` and `Stop()` replicate from server to client. Client-only feedback sounds must be created on the client.
- Do not port settings blindly: an `AudioEqualizer` has flat defaults, an `EqualizerSoundEffect` does not.

## Verify in Studio
Not run in Studio. On the first migration compare one sound A/B at 5, 20 and 60 studs and confirm the level match before converting the rest.

Related: [[Reference - Modular Audio API]], [[Reference - Sound instance]], [[Reference - SoundService]]
