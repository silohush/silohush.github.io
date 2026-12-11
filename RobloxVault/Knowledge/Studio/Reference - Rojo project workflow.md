---
title: Reference - Rojo project workflow
type: reference
region: studio
status: docs-read
verified: 2026-12-11
sources: [https://rojo.space/docs/v7/sync-details/, https://rojo.space/docs/v7/project-format/, https://raw.githubusercontent.com/rojo-rbx/rojo/master/README.md, https://raw.githubusercontent.com/rojo-rbx/rojo/master/CHANGELOG.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/projects/rojo/index.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/projects/rojo/partially-managed.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/projects/rojo/syncback.md]
tags: [rojo, tooling, sync, files, brain/studio]
---
# Reference - Rojo project workflow

**Use when:** scripts should live as files on disk (so Claude Code, git and linters can work on them) and be synced into Studio or built into a place file.

## Key facts
Version read: Rojo 7.7.1 (released 2026-10-01). Rojo is a community tool; Roblox documents it but does not maintain it.
- A project is a `default.project.json` file. Required fields: `name` and `tree`. Optional: `servePort` (default 34872), `servePlaceIds`, `placeId`, `gameId`, `serveAddress`, `globIgnorePaths`, `emitLegacyScripts` (default true), `syncbackRules`.
- Each node in `tree` may use `$className`, `$path`, `$properties`, `$ignoreUnknownInstances` (defaults to false when `$path` is set, true otherwise).
- File name decides the instance:

| File | Becomes |
|---|---|
| `Name.server.luau` | Script |
| `Name.client.luau` | LocalScript |
| `Name.luau` | ModuleScript |
| `init.luau`, `init.server.luau`, `init.client.luau` | the parent folder becomes that script (one init per folder) |
| `Name.plugin.luau` | Script with the Plugin run context |
| `Name.rbxm`, `Name.rbxmx` | model |
| `Name.json`, `Name.toml` | ModuleScript returning the data |
| `Name.txt` / `Name.csv` | StringValue / LocalizationTable |
| `Name.model.json`, `Name.meta.json` | instance description / extra properties |

- `.lua` works the same as `.luau`. The sync page lists `.lua`; the changelog confirms `.luau` support and `rojo init` generates `.luau`.
- With `emitLegacyScripts: false`, script files become `Script` instances with `RunContext` set instead of Script and LocalScript.
- Commands: `rojo init`, `rojo serve`, `rojo build -o game.rbxlx` (or `.rbxl`), `rojo plugin install`, `rojo sourcemap default.project.json --output sourcemap.json` (add `--watch`), `rojo syncback` (7.7.0 and later, one-time import of a place file into files).
- Live sync cannot carry Terrain or CSG binary data, `MeshPart.MeshId` or `HttpService.HttpEnabled`.

## How to do it
Partially managed layout (Roblox's docs recommend this for most teams: scripts from files, map and assets stay in Studio).
```json
{
  "name": "my-game",
  "emitLegacyScripts": false,
  "tree": {
    "$className": "DataModel",
    "ReplicatedStorage": {
      "Shared": { "$path": "src/shared" },
      "Packages": { "$path": "Packages" }
    },
    "ServerScriptService": {
      "Server": { "$path": "src/server" }
    },
    "StarterPlayer": {
      "StarterPlayerScripts": {
        "Client": { "$path": "src/client" }
      }
    }
  }
}
```
```text
src/server/Main.server.luau         -> ServerScriptService.Server.Main (Script)
src/server/Shop/init.luau           -> ServerScriptService.Server.Shop (ModuleScript)
src/server/Shop/Prices.luau         -> child ModuleScript of Shop
src/client/Hud.client.luau          -> StarterPlayerScripts.Client.Hud
src/shared/Config.luau              -> ReplicatedStorage.Shared.Config
```
Daily loop:
1. `rojo plugin install` once, then `rojo serve` in the project folder.
2. In Studio open the Rojo plugin and press Connect. Edits on disk appear in Studio.
3. Keep `rojo sourcemap --watch default.project.json --output sourcemap.json` running so luau-lsp resolves requires.
4. For CI or a headless check: `rojo build -o build.rbxlx`.

Pin the tool version with Rokit in `rokit.toml`:
```toml
[tools]
rojo = "rojo-rbx/rojo@7.7.1"
```

## Pitfalls
- Sync is one way by default (disk to Studio). A script edited in Studio is overwritten on the next file change. Decide which side owns each folder.
- Mapping a `$path` onto a service with `$ignoreUnknownInstances` false removes Studio-made children under it. Map sub-folders (as above), not whole services, in a partially managed project.
- Two init files in one folder is an error.
- With `emitLegacyScripts: false` a `.client.luau` file is a Script with a client run context; it runs in more containers than a LocalScript does, so do not place it under Workspace by accident.
- `rojo build` output does not contain anything that only exists in the live place (terrain, meshes), unless the project includes model files for it.

## Verify in Studio
Nothing here has been run. On first use check the installed version with `rojo --version`, connect, and confirm one file of each suffix lands with the expected class.

Related: [[Reference - Luau tooling outside Studio]], [[Guide - Testing Roblox code]], [[Guide - ModuleScript structure and require rules]]
