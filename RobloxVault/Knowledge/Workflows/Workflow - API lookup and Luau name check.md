---
title: Workflow - API lookup and Luau name check
type: workflow
region: studio
status: implemented
verified: 2026-12-11
tags: [workflow, studio, luau, brain/studio]
---
# Workflow - API lookup and Luau name check

**Status:** implemented; run on every Luau file and code block in the vault.

## Produces
Answers "does this class, property, method, event or enum exist, what is its type and default, is it deprecated" without Studio, from Roblox's official API dump. Also a static name check of Luau.

## Run
```
python3 Tools/api.py ParticleEmitter            # members, types, defaults
python3 Tools/api.py Humanoid.WalkSpeed         # one member
python3 Tools/api.py enum EasingStyle
python3 Tools/api.py search flipbook
python3 Tools/api.py check Examples Knowledge   # every .luau/.lua file and every lua block in notes
python3 Tools/api.py update                     # refresh the data when Studio updates
```

## Data
`Tools/data/roblox_api.json`: compact copy of `Full-API-Dump.json` for Studio 0.750.0.7502041 (975 classes, 670 enums), downloaded from Roblox's CDN on 2026-12-11. The build id comes from `clientsettingscdn.roblox.com`; the old `versionQTStudio` file is frozen at a 2023 build and must not be used.

## What the check proves and what it does not
RAN: unknown enums and enum items, unknown classes and services, assignments to properties that do not exist or are read-only, calls to methods and events that do not exist, deprecated members, members normal scripts cannot use.
DID NOT RUN: any code. Variable types are inferred only from `Instance.new`, `GetService` and `name: Class` annotations, so members used through other variables are not checked. Data types (Vector3, CFrame, TweenInfo) and the Luau standard library are not in the dump.

## Rule
Before delivering Luau, run `check` on it. An ERROR is a wrong name: fix it or look the member up. A clean result is evidence, not a Studio run.

Related: [[Capability Index]], [[Tool Compatibility]], [[Workflow - Vault operations]]
