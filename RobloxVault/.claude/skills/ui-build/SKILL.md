---
name: ui-build
description: Design and verify Roblox UI (HUD, shop, inventory, menus, dialogue) across viewports and input methods. Use when a brief needs an interface.
argument-hint: ""
---
# ui-build
Read `Knowledge/UI/UI styling classes - reference.md`, `Knowledge/UI/Pattern - Themed shop template.md`, and the style note.
- Write a spec JSON (tokens, viewports, elements, focus map); copy `Examples/UI/gamepad_inventory/make_spec.py` as a starting point.
- `python3 Tools/ui_check.py <spec> <outdir>`; fix tokens before elements. Cover loading, empty, error, disabled, success states where they matter.
- Build the real ScreenGui with constraints and layouts; screenshot key states and sizes in Studio when available, otherwise say the wireframe is not a render.
- Generate the real ScreenGui and styled mocks with `Tools/ui_build.py` (`Knowledge/Workflows/Workflow - UI build.md`); cartoon shops follow `Styles/Style - Cartoon simulator shop UI.md`.
- Knowledge first: open `Knowledge/Hubs/Hub - UI.md`, or run `python3 Tools/find.py "<words from the brief>" --hub ui`, and read the best matches (their Key facts and Pitfalls) before producing anything.
