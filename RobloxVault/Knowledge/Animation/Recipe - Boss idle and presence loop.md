---
title: Recipe - Boss idle and presence loop
type: recipe
region: animation
status: assumption
verified: 2026-12-12
tags: [animation, boss, idle, brain/animation]
---
# Recipe - Boss idle and presence loop

**Use when:** a large creature or boss stands in view (lobby, intro, shop pet) and must feel alive without moving its feet. Decoded from clip 13071 in [[Intake log - batch 5]]; timings are mine, from reading frames, not measured.

## What the reference does
Six frames over about 8 s: the body rises and settles (breath), the head dips forward and the shoulders roll in, the fists draw together in front of the chest, then release. The feet never move. The camera and avatar stay still, so the motion carries the scale.

## Loop plan (one 4 s loop, three layers)
| Layer | Joints | Motion | Period |
|---|---|---|---|
| Breath | Torso, Shoulders | torso up 0.15 stud and pitch 2 degrees on inhale, shoulders lift 3 degrees | 4 s, Sine |
| Weight shift | Hips, Spine | hips roll 1.5 degrees side to side, spine counter-rolls half as much | 4 s offset by 1 s |
| Gesture | Arms, Fists, Head | every second loop: fists rise 20 degrees, pull in, hold 0.4 s, release; head dips 6 degrees as they close | 8 s total |
Keep the loop closed: first and last key identical ([[Workflow - R15 pose animation]] shows the closure rule). Big bodies want slow periods; halving the periods makes the boss look small and nervous.

## Build
1. Priority Idle, `Looped = true`; the gesture variation is a second clip of `Action` priority played on a timer, not a longer loop ([[Recipe - Idle variations]], [[Reference - Animation priority, weight and blending]]).
2. Custom rig: put an `AnimationController` with an `Animator` on the model ([[Guide - Custom rigs, AnimationController and skinned meshes]]).
3. Secondary motion on cloth, chains and spikes with delayed sines ([[Technique - Secondary motion with delayed sine chains]]).
4. Eyes: a PointLight is not needed; a Neon material on the eye parts with a slow brightness pulse reads the same ([[Technique - Pulsing glow]]).
5. Preview: [[Workflow - Animation playback checks]] checks the clip file; the look still needs Studio.

## Pitfalls
- Equal amplitude on every joint reads as a robot; make each layer a different period.
- A fist gesture that starts on the loop seam pops; start it mid-loop.
