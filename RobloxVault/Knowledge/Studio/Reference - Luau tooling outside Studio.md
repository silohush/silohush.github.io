---
title: Reference - Luau tooling outside Studio
type: reference
region: studio
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/JohnnyMorganz/luau-lsp/main/README.md, https://raw.githubusercontent.com/JohnnyMorganz/StyLua/main/README.md, https://raw.githubusercontent.com/Kampfkarren/selene/main/docs/src/roblox.md, https://raw.githubusercontent.com/Kampfkarren/selene/main/docs/src/usage/configuration.md, https://raw.githubusercontent.com/UpliftGames/wally/main/README.md, https://raw.githubusercontent.com/lune-org/lune/main/README.md, https://raw.githubusercontent.com/luau-lang/luau/master/README.md, https://raw.githubusercontent.com/luau-lang/rfcs/master/docs/config-luaurc.md, https://raw.githubusercontent.com/rojo-rbx/rokit/main/README.md]
tags: [luau, tooling, lint, format, packages, brain/studio]
---
# Reference - Luau tooling outside Studio

**Use when:** setting up a file-based Roblox project so code is type-checked, linted, formatted and tested before it reaches Studio.

## Key facts
| Tool | Job | Config file |
|---|---|---|
| luau-lsp | language server: completion, diagnostics, Roblox types; also `luau-lsp analyze` for CI | `.luaurc`, editor settings `luau-lsp.*` |
| luau-analyze | type checker and linter that ships with Luau itself; knows no Roblox types on its own | `.luaurc` |
| StyLua | formatter | `stylua.toml` or `.stylua.toml`, `.styluaignore` |
| selene | linter with a Roblox standard library | `selene.toml` |
| Wally | package manager | `wally.toml`, lockfile `wally.lock` |
| Lune | standalone Luau runtime for scripts and tests outside Roblox; has a built-in library for reading place and model files | none required |
| Rokit | installs pinned versions of the tools above | `rokit.toml` |

- luau-lsp resolves `require` paths through a Rojo `sourcemap.json` (needs Rojo 7.3.0 or later).
- `.luaurc` keys: `languageMode` (`nocheck`, `nonstrict`, `strict`), `lint`, `lintErrors`, `typeErrors`, `globals`. An `aliases` key also exists (recall, unchecked).
- StyLua defaults: `column_width = 120`, `indent_type = "Tabs"`, `indent_width = 4`, `quote_style = "AutoPreferDouble"`, `call_parentheses = "Always"`, `line_endings = "Unix"`, `syntax = "All"`. Check mode: `stylua --check src`. Skip code with `-- stylua: ignore`.
- selene: `std = "roblox"` generates the Roblox standard library and refreshes it (every 6 hours by default); `selene update-roblox-std` forces it. Lint levels are `"allow"`, `"warn"`, `"deny"`.
- Wally: dependencies install into a `Packages` folder; `realm` is `shared` or `server`; commands `wally init`, `wally install`, `wally update`, `wally publish`.
- Versions read: StyLua 2.6.0, Lune 0.11.2, Rokit 1.2.0. Lune command-line details (`lune run <script>`) are recall, unchecked: its docs site did not load.

## Values: minimal configs
```toml
# rokit.toml  (run: rokit install)
[tools]
rojo = "rojo-rbx/rojo@7.7.1"
wally = "upliftgames/wally@0.3.2"
stylua = "JohnnyMorganz/StyLua@2.6.0"
```
The tool names for selene, luau-lsp and Lune follow the same `owner/repo@version` form; look up the current versions before pinning.
```json
// .luaurc
{
  "languageMode": "strict",
  "lint": { "*": true },
  "lintErrors": false,
  "typeErrors": true
}
```
```toml
# stylua.toml
syntax = "Luau"
column_width = 100
indent_type = "Tabs"
quote_style = "AutoPreferDouble"

[sort_requires]
enabled = true
```
```toml
# selene.toml
std = "roblox"

[lints]
unused_variable = "warn"
shadowing = "allow"
```
```toml
# wally.toml
[package]
name = "myname/my-game"
version = "0.1.0"
registry = "https://github.com/upliftgames/wally-index"
realm = "shared"

[dependencies]

[dev-dependencies]
```
Check order for CI or a pre-commit hook:
```text
stylua --check src
selene src
rojo sourcemap default.project.json --output sourcemap.json
luau-lsp analyze --sourcemap=sourcemap.json src      (flag spelling: recall, check --help)
```

## Pitfalls
- luau-analyze alone reports every Roblox global as unknown. Use `luau-lsp analyze`, which loads Roblox type definitions, for Roblox code.
- Without a fresh `sourcemap.json`, requires through `script.Parent` or `ReplicatedStorage` resolve to `any` and type errors disappear silently.
- StyLua with `syntax = "All"` can misread some Luau; set `"Luau"`.
- Wally's `Packages` folder must be mapped in the Rojo project and kept out of formatting and linting (`.styluaignore`, selene exclude).
- These tools check names and types, not behaviour. The vault's own name check is in [[Workflow - API lookup and Luau name check]].

## Verify in Studio
Nothing here has been run. On first use confirm each tool's version with `--version` and that an obviously wrong line (a misspelled method on a typed variable) is reported.

Related: [[Reference - Rojo project workflow]], [[Guide - Testing Roblox code]], [[Reference - Luau type annotations and strict mode]]
