---
title: Reference - Team Create, version history and packages
type: reference
region: studio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/projects/collaboration.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/projects/assets/packages.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/projects/version-history.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/projects/update-games.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/projects/assets/draft-status.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/reference/engine/classes/PackageLink.yaml]
tags: [collaboration, versions, packages, drafts, team-create, brain/studio]
---
# Reference - Team Create, version history and packages

**Use when:** more than one person (or a person and an agent) edits the same place, or a change must be rolled back.

## Key facts
**Collaboration (Team Create)**
- Access levels: Owner, Edit, Play, No Access. For a user-owned game, Edit can only be given to friends; group games use roles.
- A collaborative session saves to the cloud automatically about every four minutes.
- Scripts: the default is live scripting (everyone sees edits as typed). The alternative is **Drafts mode**, off by default, enabled in File, Experience Settings, "Enable Drafts Mode". With drafts, script edits stay local until you Commit in the Drafts window; "Compare With Server" and "Merge From Server" resolve differences. Drafts live on your machine only.
- Script history: right-click a script, View Script History.

**Version history**
- Window, Version History lists saves and publishes. "Save to Roblox with Notes" is Ctrl+Alt+S (Cmd+Option+S). Notes are required when publishing.
- Restoring an old version creates a **new** version on top. It is not published automatically: publish, then restart servers.
- Saved is not published: live servers only ever run a published version, and only new servers pick it up.

**Shipping an update**
- After publishing, Creator Dashboard, Server management, Restart Servers. Options: restart only servers on outdated versions, and a delayed restart of 1 to 60 minutes so sessions can end.
- `game.ServerRestartScheduled` fires on servers that will be restarted, with the restart time and an `Enum.CloseReason` (`DeveloperUpdate` or `RobloxMaintenance`). Use it to warn players and save.

**Packages**
- Right-click an object, Convert to Package. A `PackageLink` child appears; do not delete or move it.
- `PackageLink` properties: `AutoUpdate`, `VersionNumber`, `PackageId`, `Status`. Auto-update applies when the place is opened in Studio, only to unmodified copies, and only at the top level of nested packages.
- A modified copy must be published ("Publish to Package") before other copies can take it. Publish a nested package before its parent.
- "Update All" mass-updates copies across places; it saves those places but does not publish them.
- Scripts inside an unmodified package are read-only. Attributes on the package root act as per-copy configuration that survives updates.
- Package ownership cannot be transferred.

**Draft status for assets** (beta): an asset version can be Draft (loads only in Studio for you and collaborators) or Published.

## Steps: safe habits
1. One owner per area at a time: say which folder or script you are editing before starting. Two people editing one script in live mode overwrite each other.
2. Before a risky change, "Save to Roblox with Notes" with a note that names the change. That is the rollback point.
3. Agents work in a separate copy of the place or with Drafts mode on; never in the live shared session without a person watching.
4. Publish from one person only, with notes: what changed, what to watch.
5. After a publish: restart outdated servers with a delay, then watch errors for 15 minutes (starting value).
6. Rollback: restore the last good version, publish it, restart servers. Remember that player data written by the bad version stays; code must tolerate it.
7. Shared systems used in several places go into packages with `AutoUpdate` off for anything gameplay-critical, so an update is a decision and not a surprise.
8. Keep script sources also on disk in git when possible ([[Reference - Rojo project workflow]]): Studio's history is per place and has no branches.

## Pitfalls
- Reverting a version while others are still editing: the next auto-save from their session can write over the restore. Get everyone out first.
- Believing a publish updated the live game: old servers keep running old code until they empty or are restarted.
- Drafts are not backed up; a reinstall or another machine loses uncommitted drafts.
- Turning off Team Create ends the shared session for everyone.
- A package update that changes a ModuleScript API breaks every place that still has old callers; update and test place by place.

## Verify in Studio
Nothing here has been run. On first use confirm the menu names (Experience Settings is also labelled Game Settings in parts of the docs) and try a restore on a scratch place.

Related: [[Checklist - Publishing an experience]], Guide - Live operations (planned), [[Reference - Rojo project workflow]]
