---
title: Hub - Studio
type: hub
region: studio
status: generated
verified: 2026-12-11
tags: [hub, studio, brain/studio]
---
# Hub - Studio

Studio, MCP, external tooling, testing, profiling, publishing. **16 notes.** Written by `Tools/hubs.py`; do not edit by hand.

## Start here
- Run `python3 Tools/doctor.py` first: it says which tools exist on this machine ([[Tool Compatibility]]).
- Search: `python3 Tools/find.py "<words>" --hub studio`

## Workflows (tools that run)
- [[Workflow - API lookup and Luau name check]]

## References
- [[Reference - AssetService and InsertService asset loading]] `docs-read` - a running game must load a model by asset ID, build a MeshPart from a mesh ID, or list the places of the game.
- [[Reference - Content maturity and safety rules for design]] `docs-read` - choosing a theme, a monetisation feature or a social feature, before building it. This note lists only what the creator docs state; the full Commun
- [[Reference - Developer Console and performance tools]] `docs-read` - something is slow, memory grows, or you need numbers from a running client or server.
- [[Reference - Luau tooling outside Studio]] `docs-read` - setting up a file-based Roblox project so code is type-checked, linted, formatted and tested before it reaches Studio.
- [[Reference - Open Cloud essentials]] `docs-read` - a script outside Roblox (CI, a terminal, a tool) must publish a place, upload assets, read or write data stores, message live servers or run Luau h
- [[Reference - Roblox Studio MCP server]] `docs-read` - an agent (Claude Code) should read, edit, run or playtest a place that is open in Roblox Studio.
- [[Reference - Rojo project workflow]] `docs-read` - scripts should live as files on disk (so Claude Code, git and linters can work on them) and be synced into Studio or built into a place file.
- [[Reference - Studio plugins from code]] `docs-read` - a repeated Studio chore deserves a toolbar button or a docked panel instead of a command bar paste.
- [[Reference - Studio testing modes]] `docs-read` - choosing how to run a place in Studio and knowing what each mode does and does not prove.
- [[Reference - Team Create, version history and packages]] `docs-read` - more than one person (or a person and an agent) edits the same place, or a change must be rolled back.

## Guides
- [[Guide - Performance budgets and diagnosis playbook]] `docs-read` - setting limits before building, or a place runs badly and you need an ordered way to find why.
- [[Guide - Testing Roblox code]] `docs-read` - deciding what to unit test in a Roblox game, how to lay the tests out and where they can run.

## Recipes
- [[Recipe - Command bar one-shot scripts]] `docs-read` - a bulk edit in Studio is faster as a few lines of Luau than by hand, or an agent runs edits through `execute_luau`.

## Checklists
- [[Checklist - Publishing an experience]] `docs-read` - a place is about to go public for the first time, or before any release that changes settings.

## Pitfalls
- [[Pitfalls - Common Roblox scripting and Studio mistakes]] `docs-read` - reviewing generated or old code before it ships. Every deprecation below was checked against the API dump on the verified date; the "why" lines for

Back to [[Hubs Index]] and [[Home]].
