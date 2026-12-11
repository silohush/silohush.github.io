---
title: Guide - Authoring seamless loops
type: guide
region: audio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/Sound.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/AudioPlayer.yaml, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/audio/assets.md, Tools/data/roblox_api.json (Studio 0.750 API dump)]
tags: [audio, loops, guide, music, ambience, brain/audio]
---
# Guide - Authoring seamless loops

**Use when:** you make a looping ambience, engine, fire or music file and it must repeat without a click, gap or level bump.

## Key facts
Checked API facts:
- `Sound.Looped` repeats the whole file. With `Sound.PlaybackRegionsEnabled = true`, `Sound.LoopRegion` (NumberRange, seconds) loops a part of it and `PlaybackRegion` limits where playback starts and stops. Both default to 0 to 60000. If `LoopRegion.Min` equals `LoopRegion.Max` the playback region is used.
- `AudioPlayer` has `Looping`, `LoopRegion` and `PlaybackRegion` with no enable flag.
- `DidLoop` (`Sound`) and `Looped` (`AudioPlayer`) fire at each wrap.
- Uploads are transcoded by Roblox on import; formats accepted are mp3, ogg, wav, flac.

A click at the seam has two causes: a jump in sample value, or a jump in slope or level. A gap has one: silence at the file ends.

## Steps
Noise-like material (wind, rain, crowd, fire):
1. Render or record the loop length plus a crossfade length (0.3 to 1 s; longer for slow textures).
2. Crossfade the tail into the head: the output is the input minus the tail, with its first part replaced by `head x fade-in + tail x fade-out`. The last sample then flows into the first. Use equal-power curves (sin and cos) for noise, because uncorrelated signals lose 3 dB in the middle of a linear fade. Use linear curves for material that is nearly identical at both ends.
3. No fades at the file ends. A fade to zero is itself a level dip every loop.

Tonal material (hum, drone, engine):
1. Make the length a whole number of cycles of the lowest frequency, and of any slow modulation (LFO, vibrato). The end then meets the start at the same phase.
2. Cut on a zero crossing going in the same direction at both ends.

Music:
1. Length = bars x beats per bar x 60 / BPM. 8 bars of 4/4 at 120 BPM is exactly 16 s. Pick tempo and bar count so the sample count is whole (at 48 kHz: 768,000 samples here).
2. Reverb and delay tails must wrap. Render the loop twice in a row and keep the second pass, which starts with the tail of the first.
3. Stems for layering must all be cut to the same sample count ([[Technique - Adaptive music layers]]).

Intro plus loop in one file: put the intro first, then the loop body, and set `LoopRegion` to the body. Playback starts at 0, plays the intro once, and then cycles inside the region.

Padding guard: compressed formats can add a few milliseconds of silence at the ends, and the import transcode is outside your control. To make the seam independent of the file ends, export `[last 0.25 s of the loop][loop][first 0.25 s of the loop]` and set `LoopRegion = NumberRange.new(0.25, 0.25 + loopLength)`. The wrap then happens between two points that are continuous in the file. Prefer wav, flac or ogg for loops; mp3 is the format best known for end padding.

Check before upload: `python3 Tools/audio_check.py <loop.wav> --loop` measures the seam jump and the level at both ends.

## Code
Python, helpers in the style of `Tools/audio_synth.py` (its `wind_loop` uses the linear version of the first one). Rendered and checked on 2026-12-11: a 6 s noise loop and a 2 s 110 Hz tone both passed `audio_check.py --loop`.
```python
def make_loop(x, xf=0.5, equal_power=True):
    """Crossfade the last xf seconds into the first xf seconds. Output is xf seconds shorter."""
    k = int(SR * xf); head, tail = x[:k].copy(), x[-k:].copy(); w = np.linspace(0, 1, k)
    a, b = (np.sin(w * np.pi / 2), np.cos(w * np.pi / 2)) if equal_power else (w, 1 - w)
    y = x[:-k].copy(); y[:k] = head * a + tail * b
    return y

def padded_for_loop_region(y, pad=0.25):
    """[last pad s][loop][first pad s]; loop it with LoopRegion = (pad, pad + len(y) / SR)."""
    k = int(SR * pad); return np.concatenate([y[-k:], y, y[:k]])

def tonal_loop(freq, seconds):
    """Whole number of cycles: the end meets the start with matching value and slope."""
    cycles = round(freq * seconds); n = int(round(cycles * SR / freq))
    return np.sin(2 * np.pi * cycles * np.arange(n) / n)
```

Luau, LocalScript: intro once, then loop the body.
```lua
local SoundService = game:GetService("SoundService")

local INTRO = 4.0 -- seconds of intro before the loop body
local BODY = 16.0 -- loop body length in seconds

local music = Instance.new("Sound")
music.SoundId = "rbxassetid://0"
music.Looped = true
music.PlaybackRegionsEnabled = true
music.LoopRegion = NumberRange.new(INTRO, INTRO + BODY)
music.Parent = SoundService
if not music.IsLoaded then
	music.Loaded:Wait()
end
if music.TimeLength < INTRO + BODY then
	warn("loop region is longer than the file", music.TimeLength)
end
music:Play()
```

## Pitfalls
- Forgetting `PlaybackRegionsEnabled` on a `Sound`: the region is ignored and the whole file loops, intro included.
- A crossfade makes the file shorter by the crossfade length. Render extra, or the musical length is wrong.
- Crossfading tonal material smears pitch and produces a wobble once per loop. Use the whole-cycles method there.
- A loud one-off event inside a bed (a bird call, a clank) gives the loop away. Keep events out of beds and fire them as random one-shots ([[Recipe - Ambience beds and zones]]).
- Short loops are recognised. Aim for 20 s or more for ambience and start at a random `TimePosition`.
- DC offset makes any cut click. High-pass at 20 to 30 Hz before looping.

## Verify in Studio
Not run in Studio. Unknown until tested: whether `LoopRegion` wraps sample-accurately, and whether the import transcode adds padding to each format. First loop: upload the padded and unpadded versions, loop each for a minute on headphones, and record which is clean.

Related: [[Workflow - Audio synthesis]], [[Reference - Sound instance]], [[Sound design checklist]]
