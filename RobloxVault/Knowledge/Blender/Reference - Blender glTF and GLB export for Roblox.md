---
title: Reference - Blender glTF and GLB export for Roblox
type: reference
region: blender
status: docs-read
verified: 2026-12-11
sources: [https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/studio/importer.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/art/blender.md, https://raw.githubusercontent.com/Roblox/creator-docs/main/content/en-us/avatar/rigid-accessories/export.md, https://docs.blender.org/api/current/bpy.ops.export_scene.html, https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html]
tags: [blender, gltf, glb, export, bpy, brain/blender]
---
# Reference - Blender glTF and GLB export for Roblox

**Use when:** choosing glTF over FBX, or scripting `bpy.ops.export_scene.gltf`.

## Key facts
What the Roblox docs state about glTF (everything else is undocumented):
- The Importer accepts `.fbx`, `.obj` and `.gltf`; the hierarchy section also names `.glb`.
- `.fbx` and `.gltf` both support: multiple mesh objects and hierarchies, basic and PBR textures, cage meshes, rigs, avatar components, animation data and vertex colours. `.obj` is not in that list.
- glTF does not need the FBX scale workaround (Roblox "Blender" page).
- Hierarchy differs from FBX: the top level is a `Model`; each glTF mesh becomes a child `Model` holding **one MeshPart per primitive** (one primitive per material slot in Blender's exporter). FBX puts MeshParts directly under the top `Model`.
- Cage nodes: a `WrapLayer` is created inside the MeshPart, plus an extra `Model` per original cage node that can be deleted after import.
- If a node and its mesh share a name, one gets a `_Node` suffix (`Cover_Node`).
- Avatar body, rigid accessory and layered accessory export pages all say Blender can export either `.fbx` or `.gltf`, but give step lists only for FBX.
- Not documented: which glTF extensions are read (emissive strength, texture transform, Draco, meshopt, KTX2 or WebP images), how many animations are taken from one file, morph targets, cameras and lights.

Blender side (5.3 manual and API):
- Materials come from a **Principled BSDF**: Base Color, Metallic, Roughness, Normal (via a Normal Map node set to Tangent Space), Emission. Image textures must be PNG or JPEG; others are converted.
- glTF packs roughness in G and metallic in B of one image. Roblox wants separate single-channel maps, so check what the importer produced.
- Normal maps are tangent space with +Y (green) up, which is the OpenGL convention Roblox asks for.
- Formats: glTF Binary `.glb` (one file), glTF Separate (`.gltf` + `.bin` + textures). Embedded is off unless enabled in the add-on preferences.
- `export_format` is typed as a plain string in the API page. `'GLB'` and `'GLTF_SEPARATE'` are the identifiers (recall, not listed on the page).
- `export_influence_nb` defaults to 4 bone influences, matching Roblox's limit; `export_yup=True` converts to +Y up.

## Code
Unrun; argument names and defaults checked against the Blender 5.3 API page.

```python
import bpy

def export_glb(path: str, with_anim: bool = False) -> None:
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format='GLB',              # identifier from memory, see Key facts
        use_selection=True,
        export_yup=True,
        export_apply=True,                # apply modifiers (not Armature); blocks shape keys
        export_texcoords=True,
        export_normals=True,
        export_tangents=False,            # True when a normal map is used
        export_materials='EXPORT',
        export_image_format='AUTO',
        export_vertex_color='ACTIVE',     # 'MATERIAL' | 'ACTIVE' | 'NAME' | 'NONE'
        export_all_vertex_colors=False,
        export_cameras=False,
        export_lights=False,
        export_extras=False,
        export_skins=True,
        export_influence_nb=4,
        export_all_influences=False,
        export_def_bones=True,
        export_leaf_bone=False,
        export_morph=False,
        export_animations=with_anim,
        export_animation_mode='ACTIVE_ACTIONS',
        export_frame_step=1,
        export_force_sampling=True,
        export_draco_mesh_compression_enable=False,
    )
```

## Pitfalls
- Default `export_vertex_color='MATERIAL'` only writes colours that a material actually uses. For a vertex-colour workflow set `'ACTIVE'` or wire a Color Attribute node into Base Color.
- A mesh with three material slots becomes three MeshParts in Roblox. Use one material per object, or accept the split and plan draw calls around it.
- Keep Draco, meshopt, WebP and KTX2 off: support is undocumented.
- glTF stores split normals and UV seams as separate vertices, so the vertex count in the file is higher than Blender's statistics show.
- `export_apply=True` prevents shape key export, the same as FBX.

## Verify in Studio
Unrun. First import: the same test box as the FBX note, as `.glb`. Record scale with Scale Unit Stud, facing, the Explorer hierarchy, whether vertex colours and a Principled emission texture arrive, and whether an action comes in as an animation.

Related: [[Reference - Blender FBX export settings for Roblox]], [[Reference - Studio 3D Importer settings]], [[Guide - Vertex colours from Blender to Roblox]]
