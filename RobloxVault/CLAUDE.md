# Roblox Vault: instructions for Claude

This folder is an Obsidian vault and a Claude Code project. Start at `Home.md`.

- Entry points: `/make <brief>`, `/research <topic>`, `/learn <feedback or run ID>`, `/benchmark <suite>`. Skills live in `.claude/skills/`.
- Before building, read `Knowledge/Capability Index.md` and `Knowledge/Tool Compatibility.md`. Search the vault (`Knowledge/`, `Styles/`, `Examples/`) before writing anything new.
- Checks you can run: `python3 Tools/vault_check.py`, `python3 Tools/doctor.py`, `python3 Tools/lua_test.py <dir>`, `python3 Tools/audio_check.py`, `python3 Tools/mesh_audit.py`, `python3 Tools/anim_check.py`, `python3 Tools/ui_check.py`, `python3 Tools/vfx_check.py`, `python3 Tools/map_blockout.py`, `python3 Tools/voxel_forge.py`, `python3 Tools/runway_map.py`, `python3 Tools/ui_build.py`, `python3 Tools/anim_pose.py`.
- Report four things separately: file inspected, static check, imported into the target tool, played or listened. Say which did not happen. Do not claim Studio verification without a Studio run.
- Claims in notes are `docs-read`, `observed` or `assumption`. Values marked "(mine)" are untested starting points.
- Save lessons with `python3 Tools/learn.py add ...`. Keep project decisions in `Projects/<run>/`.
- Originals only. Third-party files need a row in `Knowledge/Sources.md`. Do not upload, publish or touch credentials unless the owner says so.
- Keep notes small: one procedure per note, frontmatter with `title`, `type`, `region`, `status`.
