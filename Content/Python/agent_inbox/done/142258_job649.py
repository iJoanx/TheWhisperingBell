import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump649.txt", "w", encoding="utf-8").write("\n".join(out))
def gp(o, n):
    try: return o.get_editor_property(n)
    except Exception as e: return "?(%s)" % str(e)[:40]
try:
    EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = EAS.get_all_level_actors()
    mounts = [a for a in acts if a.get_actor_label().startswith("WB_Mount")]
    for a in mounts[:5]:
        log("== actor %s  class %s" % (a.get_actor_label(), a.get_class().get_name()))
        o, e = a.get_actor_bounds(False)
        log("  bounds extent (m): %.0f x %.0f x %.0f" % (e.x / 50, e.y / 50, e.z / 50))
        c = a.get_component_by_class(unreal.StaticMeshComponent)
        for n in ("affect_distance_field_lighting", "distance_field_self_shadow_bias", "cast_shadow", "cast_far_shadow",
                  "affect_dynamic_indirect_lighting", "mobility"):
            log("  comp.%s = %s" % (n, gp(c, n)))
        sm = c.get_editor_property("static_mesh")
        log("  mesh %s" % sm.get_path_name())
        try:
            ns = gp(sm, "nanite_settings"); log("  nanite enabled = %s" % gp(ns, "enabled"))
        except Exception as ex: log("  nanite ? %s" % ex)
        try:
            bs = unreal.EditorStaticMeshLibrary.get_lod_build_settings(sm, 0)
            for n in ("distance_field_resolution_scale", "generate_distance_field_as_if_two_sided", "distance_field_replacement_mesh", "use_full_precision_u_vs"):
                log("  build.%s = %s" % (n, gp(bs, n)))
        except Exception as ex: log("  build settings ? %s" % ex)
        try: log("  tris LOD0 = %s" % unreal.EditorStaticMeshLibrary.get_number_verts(sm, 0))
        except Exception: pass
    for a in acts:
        if isinstance(a, unreal.DirectionalLight) or a.get_class().get_name() == "DirectionalLight":
            lc = a.get_component_by_class(unreal.DirectionalLightComponent)
            log("== sun %s" % a.get_actor_label())
            for n in ("mobility", "dynamic_shadow_distance_movable_light", "dynamic_shadow_cascades", "distance_field_shadow_distance",
                      "use_ray_traced_distance_field_shadows", "ray_start_offset_depth_scale", "far_shadow_cascade_count", "source_angle"):
                log("  %s = %s" % (n, gp(lc, n)))
    # the sun may live inside the day/night blueprint
    for a in acts:
        if "DayNight" in a.get_actor_label():
            for lc in a.get_components_by_class(unreal.DirectionalLightComponent):
                log("== sun in %s / %s" % (a.get_actor_label(), lc.get_name()))
                for n in ("mobility", "dynamic_shadow_distance_movable_light", "dynamic_shadow_cascades", "distance_field_shadow_distance",
                          "use_ray_traced_distance_field_shadows", "ray_start_offset_depth_scale", "source_angle"):
                    log("  %s = %s" % (n, gp(lc, n)))
    for cv in ("r.DistanceFields.MaxPerMeshResolution", "r.Shadow.Virtual.Enable", "r.DistanceFieldShadowing", "r.DFShadowQuality",
               "r.DistanceFields.DefaultVoxelDensity", "r.Lumen.DiffuseIndirect.Allow", "r.DynamicGlobalIlluminationMethod"):
        try: log("cvar %s = %s" % (cv, unreal.SystemLibrary.get_console_variable_int_value(cv)))
        except Exception as ex: log("cvar %s ? %s" % (cv, ex))
    log("done")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
