"""Blender -> FBX export with the settings from Roblox's export requirements. UNVERIFIED: Blender is not installed on the machine that wrote this.
Run:  blender --background model.blend --python Tools/blender/export_roblox_fbx.py -- out.fbx [--anim]
Settings come from Knowledge/Animation/Pipeline - Blender to Roblox animation.md (Path Mode Copy, Embed Textures, Apply Scalings = FBX Unit Scale, Add Leaf Bones off, Bake Animation only when keyframed).
After export: run Tools/mesh_audit.py on a GLB export of the same file, then import in Studio and record the result in the project's verification.md."""
import sys
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[0] if argv else bpy.path.abspath("//export.fbx")
anim = "--anim" in argv

bpy.ops.object.select_all(action="DESELECT")
for o in bpy.context.scene.objects:
    if o.type in {"MESH", "ARMATURE"} and not o.hide_get():
        o.select_set(True)
# Apply modifiers is handled by the exporter; freeze transforms so scale is 1 and rotation is 0 (Roblox requirement for skinned rigs).
for o in bpy.context.selected_objects:
    if o.type == "MESH":
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

bpy.ops.export_scene.fbx(
    filepath=out, use_selection=True, path_mode="COPY", embed_textures=True,
    apply_scale_options="FBX_SCALE_UNITS", add_leaf_bones=False,
    bake_anim=anim, object_types={"MESH", "ARMATURE"}, mesh_smooth_type="FACE",
)
tris = sum(len(p.vertices) - 2 for o in bpy.context.selected_objects if o.type == "MESH" for p in o.data.polygons)
print(f"EXPORTED {out} triangles~{tris} (limit 20000 per mesh)")
