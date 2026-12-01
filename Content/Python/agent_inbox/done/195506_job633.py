import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump633.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    m = unreal.load_asset('/Game/Houses/Meshes/SM_Towers_Towers_140')
    bs = SMS.get_lod_build_settings(m, 0); bs.set_editor_property('use_full_precision_u_vs', True)
    SMS.set_lod_build_settings(m, 0, bs)
    n = 0
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        if c and c.static_mesh == m:
            c.set_static_mesh(None); c.set_static_mesh(m); n += 1
            log("refreshed actor %s at %s" % (a.get_actor_label(), c.bounds.origin if hasattr(c, 'bounds') else ''))
    log("actors using SM_Towers_Towers_140: %d (not saved)" % n)
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
