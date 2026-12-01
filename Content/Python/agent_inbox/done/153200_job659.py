import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump659.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = EAS.get_all_level_actors()
    m = next(a for a in acts if a.get_actor_label() == "WB_Mount")
    c = m.get_component_by_class(unreal.StaticMeshComponent)
    c.modify(); old = c.get_editor_property("distance_field_self_shadow_bias")
    c.set_editor_property("distance_field_self_shadow_bias", 600.0)
    log("WB_Mount self shadow bias %.0f -> %.0f cm" % (old, c.get_editor_property("distance_field_self_shadow_bias")))
    dn = next(a for a in acts if "DayNight" in a.get_actor_label())
    for lc in dn.get_components_by_class(unreal.DirectionalLightComponent):
        if lc.get_name() == "DirectionalLight":
            lc.modify(); old = lc.get_editor_property("ray_start_offset_depth_scale")
            lc.set_editor_property("ray_start_offset_depth_scale", 0.01)
            log("sun ray start offset depth scale %.4f -> %.4f" % (old, lc.get_editor_property("ray_start_offset_depth_scale")))
    log("done (nothing saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
