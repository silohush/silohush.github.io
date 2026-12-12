# Roblox Vault: instructions for Claude

This folder is an Obsidian vault and a Claude Code project. Start at `Home.md`.

- Entry points: `/make <brief>`, `/research <topic>`, `/learn <feedback or run ID>`, `/benchmark <suite>`. Skills live in `.claude/skills/`.
- Before building, read `Knowledge/Capability Index.md` and `Knowledge/Tool Compatibility.md`.
- Find knowledge first: `python3 Tools/find.py "<words from the brief>"` ranks the notes; each discipline has a hub in `Knowledge/Hubs/` (Luau, Gameplay, Animation, Blender, Audio, VFX, World Building, UI, Studio, Design). Read the top matches before writing code or assets, and follow their Pitfalls sections.
- Before delivering Luau: `python3 Tools/api.py check <file or folder>` (names against the official API dump); look members up with `python3 Tools/api.py <Class>` instead of guessing.
- After adding or renaming notes run `python3 Tools/links_fix.py`, `python3 Tools/hubs.py`, `python3 Tools/brain.py`, `python3 Tools/vault_check.py`. Topics other notes mention as `(planned)` are listed in `Knowledge/Planned notes.md`.
- Checks you can run: `python3 Tools/vault_check.py`, `python3 Tools/doctor.py`, `python3 Tools/lua_test.py <dir>`, `python3 Tools/audio_check.py`, `python3 Tools/mesh_audit.py`, `python3 Tools/anim_check.py`, `python3 Tools/ui_check.py`, `python3 Tools/vfx_check.py`, `python3 Tools/map_blockout.py`, `python3 Tools/voxel_forge.py`, `python3 Tools/runway_map.py`, `python3 Tools/polearm_forge.py`, `python3 Tools/ui_build.py`, `python3 Tools/anim_pose.py`.
- Report four things separately: file inspected, static check, imported into the target tool, played or listened. Say which did not happen. Do not claim Studio verification without a Studio run.
- Claims in notes are `docs-read` (checked against official docs on the `verified` date), `recall` (from memory, unchecked), `observed` or `assumption`. Prefer `docs-read` notes when two disagree. Values marked "(mine)" are untested starting points.
- Save lessons with `python3 Tools/learn.py add ...`. Keep project decisions in `Projects/<run>/`.
- Originals only. Third-party files need a row in `Knowledge/Sources.md`. Do not upload, publish or touch credentials unless the owner says so.
- Keep notes small: one procedure per note, frontmatter with `title`, `type`, `region`, `status`.
