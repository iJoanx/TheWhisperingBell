import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump528.txt", "w", encoding="utf-8").write("\n".join(out))
B = '/Game/ThirdPerson/Blueprints/'
SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SL = unreal.SubobjectDataBlueprintFunctionLibrary
try:
    bp = unreal.load_asset(B + 'CBP_Familiar_Rat')
    comps = {}
    for hd in SDS.k2_gather_subobject_data_for_blueprint(bp):
        d = SL.get_data(hd); comps[str(SL.get_variable_name(d))] = SL.get_object_for_blueprint(d, bp)
    mesh, mos, fp = comps['Mesh'], comps['MeshOwnerSee'], comps['FirstPersonCamera']
    try: sock = fp.get_editor_property('attach_socket_name')
    except Exception: sock = 'head (from your screenshot)'
    log("FP camera socket=%s rel=%s" % (sock, fp.get_editor_property('relative_location')))
    # spawn a temporary actor of the rat class far away to read real world positions, then destroy it
    world = unreal.UnrealEditorSubsystem().get_editor_world()
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(bp.generated_class(), unreal.Vector(0, 0, 100000), unreal.Rotator(0, 0, 0))
    try:
        cap = actor.get_component_by_class(unreal.CapsuleComponent)
        cams = actor.get_components_by_class(unreal.CameraComponent)
        center = cap.get_world_location().z
        for c in cams:
            log("camera %s: %.2f cm above capsule centre" % (c.get_name(), c.get_world_location().z - center))
        for sk in actor.get_components_by_class(unreal.SkeletalMeshComponent):
            if sk.does_socket_exist('head'):
                log("%s head bone: %.2f cm above capsule centre" % (sk.get_name(), sk.get_socket_location('head').z - center))
        log("capsule half height %.1f" % cap.get_unscaled_capsule_half_height())
    finally:
        actor.destroy_actor()
    log("(temporary rat removed from the level)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
