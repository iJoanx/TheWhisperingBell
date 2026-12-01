import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump909.txt"
L = []
WO = "/Game/Menus/WB_Options"
SG = "/Game/Menus/SG_TWBSettings"
GMS = ["/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode", "/Game/Maps/Menus/BP_MainMenuGmamemode"]
SLOT = "TWBSettings2"
MIX = "/Game/Sounds/Classes/SMix_Settings.SMix_Settings"
def bpref(p):
    return T.ref(p + "." + p.split("/")[-1])
def gnodes(bp, g):
    return list(BT_.find_nodes(unreal.load_object(None, T.graph(bp, g)["refPath"])))
def clear_fn(bp, g):
    for n in gnodes(bp, g):
        if n.get_class().get_name() not in ("K2Node_FunctionEntry", "K2Node_FunctionResult"):
            BT_.delete_node(n)
def clear_bodies(bp, g):
    k = 0
    for n in gnodes(bp, g):
        if n.get_class().get_name() not in ("K2Node_Event", "K2Node_ComponentBoundEvent"):
            BT_.delete_node(n); k += 1
    return k

H = "/Game/Level/WhisperingBell/Meshes/Props/Horse/Animations/"
DIR = "/Game/Level/WhisperingBell/Blueprints/Horse"
HORSE = DIR + "/BP_Horse"
def sub_obj(sds, h):
    return unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h))
try:
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    if not unreal.EditorAssetLibrary.does_asset_exist(HORSE):
        f = unreal.BlueprintFactory(); f.set_editor_property("parent_class", unreal.Character)
        bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_Horse", DIR, unreal.Blueprint, f)
        handles = sds.k2_gather_subobject_data_for_blueprint(bp)
        names = {}
        for h in handles:
            o = sub_obj(sds, h)
            if o: names[o.get_name()] = h
        L.append("inherited: %s" % list(names.keys()))
        root = handles[0]
        # spring arm on the root, camera on the arm
        h_arm, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.SpringArmComponent, blueprint_context=bp))
        sds.rename_subobject(h_arm, unreal.Text("CameraBoom"))
        arm = sub_obj(sds, h_arm)
        arm.set_editor_property("target_arm_length", 650.0)
        arm.set_editor_property("relative_location", unreal.Vector(0, 0, 90))
        arm.set_editor_property("use_pawn_control_rotation", True)
        arm.set_editor_property("enable_camera_lag", True)
        arm.set_editor_property("camera_lag_speed", 10.0)
        h_cam, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=h_arm, new_class=unreal.CameraComponent, blueprint_context=bp))
        sds.rename_subobject(h_cam, unreal.Text("FollowCamera"))
        L.append("components added")
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp = unreal.load_asset(HORSE)
    cdo = unreal.get_default_object(bp.generated_class())
    cap = cdo.get_editor_property("capsule_component")
    cap.set_editor_property("capsule_half_height", 110.0); cap.set_editor_property("capsule_radius", 50.0)
    m = cdo.get_editor_property("mesh")
    m.set_editor_property("skeletal_mesh_asset", unreal.load_asset(H + "horse"))
    m.set_editor_property("relative_location", unreal.Vector(0, 0, -110))
    m.set_editor_property("relative_rotation", unreal.Rotator(0, 0, -90))   # roll, pitch, yaw order in Python Rotator(roll=0,pitch=0,yaw=-90)
    m.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    ad = m.get_editor_property("animation_data")
    ad.set_editor_property("anim_to_play", unreal.load_asset(DIR + "/BS_Horse_Gaits"))
    ad.set_editor_property("saved_looping", True); ad.set_editor_property("saved_playing", True)
    m.set_editor_property("animation_data", ad)
    cm = cdo.get_editor_property("character_movement")
    cm.set_editor_property("max_walk_speed", 170.0)
    cm.set_editor_property("orient_rotation_to_movement", True)
    cm.set_editor_property("rotation_rate", unreal.Rotator(0, 0, 160))
    cm.set_editor_property("jump_z_velocity", 520.0)
    cm.set_editor_property("air_control", 0.15)
    cm.set_editor_property("braking_deceleration_walking", 600.0)
    cm.set_editor_property("max_acceleration", 900.0)
    cdo.set_editor_property("use_controller_rotation_yaw", False)
    cdo.set_editor_property("auto_possess_ai", unreal.AutoPossessAI.DISABLED)
    L.append("mesh rot %s" % m.get_editor_property("relative_rotation"))
    # variables
    have = str(T.call(T.BT, "list_variables", {"blueprint": bpref(HORSE)}))
    for nm, ty in (("Mounted", "bool"), ("Galloping", "bool"), ("AnimState", "int"), ("WalkSpeed", "float"), ("TrotSpeed", "float"), ("GallopSpeed", "float"), ("MountRange", "float"), ("LookScale", "float"), ("RiderOffset", "vector")):
        if nm not in have:
            try: T.call(T.BT, "add_variable", {"blueprint": bpref(HORSE), "name": nm, "type_name": ty}); L.append("var %s ok" % nm)
            except Exception as e: L.append("var %s FAIL %s" % (nm, str(e)[:200]))
    if "Rider" not in have:
        for ty in ("Character", "/Script/Engine.Character", "object:/Script/Engine.Character", "Character Object Reference"):
            try:
                T.call(T.BT, "add_variable", {"blueprint": bpref(HORSE), "name": "Rider", "type_name": ty}); L.append("Rider ok with %s" % ty); break
            except Exception as e: L.append("Rider fail %s: %s" % (ty, str(e)[:150]))
    T.call(T.BT, "compile_blueprint", {"blueprint": bpref(HORSE)})
    cdo = unreal.get_default_object(bp.generated_class())
    for nm, v in (("WalkSpeed", 170.0), ("TrotSpeed", 380.0), ("GallopSpeed", 850.0), ("MountRange", 300.0), ("LookScale", 1.0), ("RiderOffset", unreal.Vector(0, 0, 85))):
        try: cdo.set_editor_property(nm, v)
        except Exception as e: L.append("default %s err %s" % (nm, e))
    for nm in ("WalkSpeed", "TrotSpeed", "GallopSpeed", "MountRange", "LookScale", "RiderOffset"):
        try: unreal.BlueprintEditorLibrary.set_blueprint_variable_instance_editable(bp, nm, True)
        except Exception as e: L.append("editable %s err %s" % (nm, e))
    L.append("vars: %s" % T.call(T.BT, "list_variables", {"blueprint": bpref(HORSE)}))
    # node types I need
    g = T.graph(HORSE, "EventGraph")
    for flt in ("IsInputKeyDown", "GetInputMouseDelta", "AddControllerYawInput", "AddControllerPitchInput", "AddMovementInput", "GetControlRotation", "SetControlRotation", "Possess", "AttachActorToComponent", "DetachFromActor", "DisableMovement", "SetMovementMode", "PlayAnimation", "SingleNodeInstance", "BlendSpacePosition", "SetAnimationMode", "MaxWalkSpeed", "IsFalling", "GetVelocity", "VectorLengthXY", "KeyboardEvents|E", "KeyboardEvents|Caps", "KeyboardEvents|Space", "EnableInput", "GetPlayerCharacter", "GetMesh", "RotateVector", "GetForwardVector", "GetRightVector", "SetActorEnableCollision"):
        try:
            r = T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": flt, "context_pins": []})
            L.append("%s: %s" % (flt, [x for x in r if "Casting" not in x][:12]))
        except Exception as e: L.append("%s err %s" % (flt, e))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
