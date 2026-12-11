---
title: Reference - SoundService
type: reference
region: audio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/SoundService.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/ListenerLocation.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/ListenerType.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/ReverbType.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/enums/VolumetricAudio.yaml, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [audio, soundservice, reference, listener, brain/audio]
---
# Reference - SoundService

**Use when:** you set global audio behaviour: who hears a client-played sound, where the listener is, reverb, Doppler, and the defaults for the Audio API.

## Key facts
Properties that affect classic `Sound` only (the docs say none of these touch `AudioPlayer` or `AudioEmitter`):
- `RespectFilteringEnabled`: true means a `Sound:Play()` called by a client stays on that client; false lets it replicate to everyone. The docs text says the default is true, the API dump says the class default is false. Set it to true explicitly in Studio and never rely on the default.
- `AmbientReverb` (`Enum.ReverbType`, default NoReverb): one preset on every `Sound`. Items: NoReverb, GenericReverb, PaddedCell, Room, Bathroom, LivingRoom, StoneRoom, Auditorium, ConcertHall, Cave, Arena, Hangar, CarpettedHallway, Hallway, StoneCorridor, Alley, Forest, City, Mountains, Quarry, Plain, ParkingLot, SewerPipe, UnderWater.
- `DistanceFactor` (default 3.33): studs per metre for the Doppler calculation. Raise it only when the world scale is unusual.
- `DopplerScale` (default 1): strength of Doppler pitch shift on 3D sounds. 0 turns it off.
- `RolloffScale` (default 1): steepness of 3D attenuation. Attenuation still starts at `RollOffMinDistance` and still ends at `RollOffMaxDistance`.
- `VolumetricAudio` (`Disabled`, `Automatic`, `Enabled`; default Automatic; not scriptable, set it in Studio): Enabled makes a `Sound` in a `Part` emit from the whole part volume. `Automatic` currently equals `Disabled`. No effect on attachments or mesh parts.
- `ListenerType` (default Camera), `ListenerCFrame`, `ListenerObject`: the listener for 3D `Sound`s. The docs warn the properties may not be rolled out to everyone and say to use the methods below.

Properties for the Audio API:
- `DefaultListenerLocation` (`Enum.ListenerLocation`, default Default): `Default` (depends on the voice setup), `None` (you create listeners), `Character` (listener on an attachment on the character's PrimaryPart, turned each frame to face where the camera faces), `Camera` (listener parented to `Workspace.CurrentCamera`). `Character` and `Camera` also create an `AudioDeviceOutput` under `SoundService` and a `Wire` from the listener to it. The Studio property window shows it as ListenerLocation in some guides.
- `AcousticSimulationEnabled` (default false): global switch for occlusion, diffraction and reverberation between `AudioEmitter` and `AudioListener`. The emitter and the listener each have their own flag (default true) and all three must be true. The API dump also lists `OcclusionEnabled`, `DiffractionEnabled` and `ReverbEnabled` (bool, default true) on the service; they are not on the docs page yet.
- `CharacterSoundsUseNewApi` (`Enum.RolloutState`: Default, Disabled, Enabled; plugin-security write, so set it in Studio): whether the built-in character sounds are built from `AudioPlayer` and `AudioEmitter` or from `Sound`.

`AudioApiByDefault` exists in the API dump but is hidden and RobloxScriptSecurity, so game scripts cannot read or set it. The switch you can use for voice is `VoiceChatService.UseAudioApi`; see [[Reference - Voice chat essentials]].

Methods:
- `PlayLocalSound(sound)`: plays a copy for this client only, wherever the original is parented. The copy keeps `Volume`, `TimePosition`, `PlaybackSpeed`, spatialisation and effects including its `SoundGroup`. It ignores `Looped` and `AmbientReverb`.
- `SetListener(listenerType, ...)` and `GetListener()`: `Camera` (nil argument, the default), `CFrame` (a CFrame), `ObjectPosition` (a BasePart: its position with the camera's rotation), `ObjectCFrame` (a BasePart: its full CFrame).
- `GetMixerTime()`: seconds on the audio mixer clock, sample accurate and monotonic, arbitrary start, different per machine. It is the time base for `AudioPlayer:Play(atTime)` and `AudioPlayer:Stop(atTime)`.

## Code
LocalScript in StarterPlayerScripts.
```lua
local Players = game:GetService("Players")
local SoundService = game:GetService("SoundService")

local player = Players.LocalPlayer

-- Hear the world from the character's head in a top-down or far third-person camera.
local function bindListener(character: Model)
	local head = character:WaitForChild("Head")
	SoundService:SetListener(Enum.ListenerType.ObjectPosition, head)
end

if player.Character then
	bindListener(player.Character)
end
player.CharacterAdded:Connect(bindListener)

-- Cave reverb while inside a zone (classic Sounds only).
local function setCave(inside: boolean)
	SoundService.AmbientReverb = if inside then Enum.ReverbType.Cave else Enum.ReverbType.NoReverb
end
setCave(false)
```

## Pitfalls
- Listener at the camera is wrong for far cameras: everything near the character sounds distant. Move the listener to the character.
- `AmbientReverb`, `DopplerScale`, `RolloffScale` and `SetListener` do nothing for the Audio API. Use `AudioReverb`, attenuation curves and `AudioListener` placement there.
- Setting `ListenerObject` to nil with an object listener type silences all 3D sounds.
- A server script cannot call `PlayLocalSound` for a player. Fire a remote and play on the client.
- `GetMixerTime()` cannot synchronise two machines.

## Verify in Studio
Not run in Studio. Check: the value of `RespectFilteringEnabled` in a new place, and that the listener rebinding survives respawn.

Related: [[Reference - Sound instance]], [[Reference - Modular Audio API]], [[Technique - 3D audio roll-off and occlusion]]
