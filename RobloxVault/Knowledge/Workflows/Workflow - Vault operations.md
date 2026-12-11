---
title: Workflow - Vault operations
type: workflow
region: process
status: implemented, run
verified: 2026-12-11
tags: [workflow, process, brain/process]
---
# Workflow - Vault operations

**Status:** implemented, run

## Produces
Health checks, new jobs, lesson capture, benchmark scaffolding.

## Needs
Python 3.

## Run
```
python3 Tools/doctor.py --write
python3 Tools/vault_check.py
python3 Tools/new_project.py "<brief>"
python3 Tools/learn.py add --class preventable_defect --workflow "Workflow - Audio synthesis" --note "..."
python3 Tools/benchmark.py list
```

## Expected inputs
A brief string, or a lesson with its cause class.

## Accepted defaults
Job folders are named `YYYY-MM-DD-slug`; reruns never overwrite.

## Editable output
All plain text.

## Import or install into the target tool
Open the folder as an Obsidian vault. Claude Code reads `CLAUDE.md` and `.claude/skills/`.

## Validation steps (what actually ran, and what did not)
RAN: doctor, vault_check, new_project, learn, benchmark list and report.

## Known-good example
`Projects/_template/`, `Knowledge/Lessons.md`.

## Recovery
`vault_check` lists broken links, missing frontmatter and stale index paths: fix them before ending a session.

## Related
[[Process - Startup check]], [[Process - Make loop]], [[Lessons]]
