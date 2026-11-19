import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump605.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    m = unreal.load_asset('/Game/Sewers/Meshes/SM_Ladder')
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    log("SM_Ladder simple collision shapes: %s, convex: %s, complexity: %s" % (sms.get_simple_collision_count(m), sms.get_convex_collision_count(m), sms.get_collision_complexity(m)))
    refs = unreal.AssetRegistryHelpers.get_asset_registry().get_referencers('/Game/Sewers/Meshes/SM_Ladder', unreal.AssetRegistryDependencyOptions())
    log("used by: %s" % [str(r) for r in refs])
    cls = unreal.EditorAssetLibrary.load_blueprint_class('/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry')
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_class() != cls: continue
        c = {x.get_name(): x for x in a.get_components_by_class(unreal.SceneComponent)}
        l = c.get('Ladder'); cap = c.get('Capsule')
        log("%s ladder=%s capsule=%s parent=%s" % (a.get_actor_label(), l.get_world_location() if l else None, cap.get_world_location() if cap else None, l.get_attach_parent().get_name() if l and l.get_attach_parent() else None))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
