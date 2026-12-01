import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump650.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    before = unreal.SystemLibrary.get_console_variable_int_value("r.DistanceFields.MaxPerMeshResolution")
    unreal.SystemLibrary.execute_console_command(world, "r.DistanceFields.MaxPerMeshResolution 512")
    after = unreal.SystemLibrary.get_console_variable_int_value("r.DistanceFields.MaxPerMeshResolution")
    log("MaxPerMeshResolution %s -> %s%s" % (before, after, "" if after == 512 else "  (read-only at runtime: needs the ini line + an editor restart)"))
    EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    a = next(x for x in EAS.get_all_level_actors() if x.get_actor_label() == "WB_Mount")
    c = a.get_component_by_class(unreal.StaticMeshComponent)
    c.modify()
    c.set_editor_property("distance_field_self_shadow_bias", 200.0)
    c.mark_render_state_dirty()
    log("WB_Mount self shadow bias = %s cm" % c.get_editor_property("distance_field_self_shadow_bias"))
    sm = c.get_editor_property("static_mesh")
    bs = unreal.EditorStaticMeshLibrary.get_lod_build_settings(sm, 0)
    bs.set_editor_property("distance_field_resolution_scale", 4.0)
    unreal.EditorStaticMeshLibrary.set_lod_build_settings(sm, 0, bs)      # rebuilds the mesh (and its distance field)
    bs2 = unreal.EditorStaticMeshLibrary.get_lod_build_settings(sm, 0)
    log("WB_Mount DF resolution scale = %s, full precision UVs = %s" % (bs2.get_editor_property("distance_field_resolution_scale"), bs2.get_editor_property("use_full_precision_u_vs")))
    log("done (nothing saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
