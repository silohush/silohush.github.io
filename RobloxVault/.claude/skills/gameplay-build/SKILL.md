---
name: gameplay-build
description: Write and test Luau systems (data, remotes, combat, progression, onboarding) and connect them into a playable loop. Use when a brief needs logic or a full experience.
argument-hint: ""
---
# gameplay-build
Read `Knowledge/Gameplay/Secure remotes checklist.md`, `Knowledge/Gameplay/DataStore safety checklist.md`, `Knowledge/Workflows/Workflow - Gameplay logic tests.md`.
- Keep logic in portable modules with injected services and write tests under `Examples/` style: `python3 Tools/lua_test.py <dir>`. Thin Roblox adapters stay separate.
- Validate everything from the client on the server, and test rejection. Test disconnects, repeated actions and cleanup.
- Full experience: onboarding, core loop, feedback, progression, a complete session, new-player and returning-player runs, device targets. Studio playtest is required before claiming it works.
- Knowledge first: open `Knowledge/Hubs/Hub - Gameplay.md` and `Knowledge/Hubs/Hub - Luau.md`, or run `python3 Tools/find.py "<words from the brief>" --hub gameplay`, and read the best matches (their Key facts and Pitfalls) before producing anything.
