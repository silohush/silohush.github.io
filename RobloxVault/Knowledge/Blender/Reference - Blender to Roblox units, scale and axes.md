---
title: Reference - Blender to Roblox units, scale and axes
type: reference
region: blender
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/blender.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/importer.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/physics/units.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/avatar/character-bodies/specifications.md, https://docs.blender.org/api/current/bpy.types.UnitSettings.html, https://docs.blender.org/api/current/bpy.ops.export_scene.html, https://docs.blender.org/manual/en/latest/files/import_export/fbx_legacy.html, "Tools/data/roblox_api.json (Studio 0.750 API dump)"]
tags: [blender, scale, axes, units, import, brain/blender]
---
# Reference - Blender to Roblox units, scale and axes

**Use when:** setting up a .blend for Roblox, or a model arrives the wrong size or facing the wrong way.

## Key facts
- Roblox length unit is the stud. Roblox's own conversion table gives 1 stud = 28 cm (so 1 m is about 3.57 studs). The physics engine does no unit conversion; the figure only matters when you want real-world proportions.
- Official setup (Roblox "Blender" page): Scene properties > Units > **Unit System: None**, Rotation: Degrees. Then 1 Blender unit is treated as 1 stud. In bpy: `scene.unit_settings.system = 'NONE'` (values `'NONE' | 'METRIC' | 'IMPERIAL'`).
- FBX: export with **Apply Scalings = FBX Units Scale** (`apply_scale_options='FBX_SCALE_UNITS'`) and leave every other scale at 1.0. The docs call this the recommended way; a default-settings FBX imports "unexpectedly large". Documented fallbacks: export Scale 0.01, or Scene Unit Scale 0.01 (the docs warn the last one breaks cameras and modifiers).
- glTF: the Roblox page says glTF does not need the extra scaling configuration.
- Studio Importer, File Geometry > **Scale Unit**, default Studs. `Enum.MeshScaleUnit`: Stud, Meter, CM, MM, Foot, Inch. Use Stud when the file was authored 1 unit = 1 stud. The conversion factor Studio applies for Meter is not stated in the docs.
- Axes. Blender: +Z up; the front view looks along +Y, so a model's face points to -Y (the FBX manual page states "Blender uses Y Forward, Z Up"). Roblox: +Y up; a part's Front face (`Enum.NormalId.Front`) is -Z (recall for the sign).
- Importer File Transform: **World Forward** default Front, **World Up** default Top (both `Enum.NormalId`).
- Blender FBX exporter defaults: `axis_forward='-Z'`, `axis_up='Y'`. The glTF exporter has only `export_yup=True` (+Y up).

## Values
| Stage | Setting | Value |
|---|---|---|
| Blender scene | Unit System | None |
| Blender scene | Unit Scale | 1.0 |
| Object | Scale / Rotation | applied (1,1,1 / 0,0,0) |
| FBX export | Apply Scalings | FBX Units Scale |
| FBX export | Scale | 1.0 |
| FBX export | Forward / Up | see below |
| Studio import | Scale Unit | Stud |
| Studio import | World Forward / Up | Front / Top |

Forward axis: the docs give two statements that have to be reconciled by a test.
- Roblox "Blender" page: export with **Forward = Z Forward, Up = Y Up**.
- Character body specification: characters must face **positive Z** and stand in positive Y in the exported file. A character that faces Blender's front view (-Y) lands on +Z in the file with Blender's **default** `-Z Forward`, not with `Z Forward` (derivation: the exporter maps Blender +Y to the chosen forward axis).
Use the default `-Z Forward, Y Up` for rigs so the file matches the character spec, and treat props the same way until a test says otherwise.

## Pitfalls
- A scene left on Metric still exports 1 unit per metre; with FBX Units Scale that is 1 stud per Blender metre, so a 1.8 m human becomes 1.8 studs (a Roblox avatar is roughly 5 to 6 studs tall). Model in stud numbers.
- Unapplied object scale survives into the FBX and multiplies with the importer scale.
- Do not fix facing by rotating the object 180 degrees and leaving the rotation unapplied; rigs need rotation 0,0,0.

## Verify in Studio
Nothing here has been run. First import: a 4 x 2 x 1 unit box with an arrow extruded on the -Y face and a bump on +X. Confirm Size reads 4, 1, 2 (X, Y, Z) with Scale Unit Stud, record which way the arrow points (Front face = -Z) for both `-Z` and `Z` forward, and write the result into this note.

Related: [[Reference - Blender FBX export settings for Roblox]], [[Reference - Studio 3D Importer settings]], Pitfalls - Blender to Roblox import failures (planned)
