import bpy, os, sys, math
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC = os.environ.get("SOURCE_GLB", os.path.join(ROOT, "Violet_Shadow_Cadet_idle.glb"))
OUT = os.environ.get("OUTPUT_GLB", os.path.join(ROOT, "output", "character_rigged.glb"))
os.makedirs(os.path.dirname(OUT), exist_ok=True)

if not os.path.isfile(SRC):
    raise FileNotFoundError("GLB input missing: " + SRC)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=SRC)

meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
if not meshes:
    raise RuntimeError("The GLB contains no mesh objects.")
if any(o.type == "ARMATURE" for o in bpy.context.scene.objects):
    raise RuntimeError("Source already contains an armature; refusing to create a duplicate rig.")

# Normalize character height to a practical game scale while preserving proportions.
bpy.context.view_layer.update()
zmin = min((o.matrix_world @ Vector(c)).z for o in meshes for c in o.bound_box)
zmax = max((o.matrix_world @ Vector(c)).z for o in meshes for c in o.bound_box)
height = zmax - zmin
if height <= 1e-5:
    raise RuntimeError("Could not determine character height.")
scale = 1.7 / height
for o in meshes:
    o.location *= scale
    o.scale *= scale
bpy.context.view_layer.update()

# Rigify's human metarig provides a conventional humanoid skeleton.
try:
    bpy.ops.preferences.addon_enable(module="rigify")
except Exception as exc:
    raise RuntimeError("Rigify add-on is unavailable in this Blender build: " + str(exc))

bpy.ops.object.select_all(action="DESELECT")
bpy.ops.object.armature_human_metarig_add()
meta = bpy.context.object
meta.name = "Character_Metarig"
meta.data.name = "Character_MetarigData"
# Fit the default human metarig to the imported character's bounding box.
bpy.context.view_layer.update()
rig_h = max((meta.matrix_world @ Vector(c)).z for c in meta.bound_box) - min((meta.matrix_world @ Vector(c)).z for c in meta.bound_box)
if rig_h > 1e-5:
    meta.scale *= (1.7 / rig_h)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

bpy.ops.object.select_all(action="DESELECT")
meta.select_set(True)
bpy.context.view_layer.objects.active = meta
bpy.ops.pose.rigify_generate()
rig = bpy.context.object
rig.name = "Character_Rig"

# Parent every imported mesh with automatic weights. This is a starting rig,
# not a substitute for artist weight-paint cleanup on complex armor/accessories.
for mesh in meshes:
    bpy.ops.object.select_all(action="DESELECT")
    mesh.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    try:
        bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    except Exception as exc:
        print("WARNING: auto weights failed for", mesh.name, exc)
        mesh.parent = rig
        mod = mesh.modifiers.new("Character_Rig", "ARMATURE")
        mod.object = rig

# Simple looping starter actions. Bone names are checked so Blender versions
# with slightly different Rigify naming do not fail the whole export.
def make_action(name, frames, curves):
    bpy.context.scene.frame_start = frames[0]
    bpy.context.scene.frame_end = frames[-1]
    bpy.ops.object.select_all(action="DESELECT")
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    for pb in rig.pose.bones:
        pb.rotation_mode = "XYZ"
        pb.location = (0, 0, 0)
        pb.rotation_euler = (0, 0, 0)
    for frame, values in curves:
        bpy.context.scene.frame_set(frame)
        for bone_name, rot in values.items():
            pb = rig.pose.bones.get(bone_name)
            if pb:
                pb.rotation_euler = rot
                pb.keyframe_insert(data_path="rotation_euler", frame=frame, group=bone_name)
    bpy.ops.object.mode_set(mode="OBJECT")
    action = rig.animation_data.action
    action.name = name
    for fc in action.fcurves:
        for key in fc.keyframe_points:
            key.interpolation = "BEZIER"
        fc.modifiers.new("CYCLES")
    return action

# Idle breathing uses subtle torso/shoulder motion; walk/run clips are starter
# cycles intended for animator refinement and retargeting.
make_action("Idle_Loop", (1, 48), [
    (1, {"spine": (0,0,0), "spine.001": (0,0,0)}),
    (24, {"spine": (0.018,0,0), "spine.001": (-0.012,0,0)}),
    (48, {"spine": (0,0,0), "spine.001": (0,0,0)}),
])
make_action("Walk_Loop", (1, 24), [
    (1, {"thigh.L": (0.45,0,0), "thigh.R": (-0.45,0,0), "upper_arm.L": (-0.22,0,0), "upper_arm.R": (0.22,0,0)}),
    (7, {"thigh.L": (0,0,0), "thigh.R": (0,0,0), "upper_arm.L": (0,0,0), "upper_arm.R": (0,0,0)}),
    (13, {"thigh.L": (-0.45,0,0), "thigh.R": (0.45,0,0), "upper_arm.L": (0.22,0,0), "upper_arm.R": (-0.22,0,0)}),
    (19, {"thigh.L": (0,0,0), "thigh.R": (0,0,0), "upper_arm.L": (0,0,0), "upper_arm.R": (0,0,0)}),
    (24, {"thigh.L": (0.45,0,0), "thigh.R": (-0.45,0,0), "upper_arm.L": (-0.22,0,0), "upper_arm.R": (0.22,0,0)}),
])
make_action("Run_Loop", (1, 18), [
    (1, {"thigh.L": (0.8,0,0), "thigh.R": (-0.8,0,0), "upper_arm.L": (-0.55,0,0), "upper_arm.R": (0.55,0,0)}),
    (5, {"thigh.L": (0,0,0), "thigh.R": (0,0,0), "upper_arm.L": (0,0,0), "upper_arm.R": (0,0,0)}),
    (10, {"thigh.L": (-0.8,0,0), "thigh.R": (0.8,0,0), "upper_arm.L": (0.55,0,0), "upper_arm.R": (-0.55,0,0)}),
    (14, {"thigh.L": (0,0,0), "thigh.R": (0,0,0), "upper_arm.L": (0,0,0), "upper_arm.R": (0,0,0)}),
    (18, {"thigh.L": (0.8,0,0), "thigh.R": (-0.8,0,0), "upper_arm.L": (-0.55,0,0), "upper_arm.R": (0.55,0,0)}),
])

bpy.ops.object.mode_set(mode="OBJECT") if rig.mode != "OBJECT" else None
bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", use_selection=True,
                          export_animations=True, export_skins=True, export_apply=False)
print("EXPORTED", OUT)
