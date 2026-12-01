import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump682.txt"
L = []
def g(o, p):
    try: return o.get_editor_property(p)
    except Exception as e: return "?(%s)" % e
try:
    world = unreal.EditorLevelLibrary.get_editor_world()
    L.append("world %s" % world.get_path_name())
    ws = world.get_world_settings()
    for p in ["default_hlod_layer", "enable_world_bounds_checks"]:
        L.append("ws.%s = %s" % (p, g(ws, p)))
    wp = g(ws, "world_partition")
    L.append("world_partition = %s" % wp)
    if wp and not isinstance(wp, str):
        for p in ["runtime_hash", "enable_streaming", "default_hlod_layer"]:
            L.append("wp.%s = %s" % (p, g(wp, p)))
        rh = g(wp, "runtime_hash")
        if rh and not isinstance(rh, str):
            L.append("runtime_hash class %s" % rh.get_class().get_name())
            for p in ["grids", "runtime_partitions", "enable_z_culling"]:
                v = g(rh, p)
                L.append("rh.%s = %s" % (p, v))
                try:
                    for it in v:
                        L.append("   item: %s" % it)
                        for q in ["grid_name", "cell_size", "loading_range", "block_on_slow_streaming", "debug_color",
                                  "client_only_visible", "hlod_layer", "name", "hlod_setups", "loading_range"]:
                            try: L.append("      %s = %s" % (q, it.get_editor_property(q)))
                            except Exception: pass
                except Exception:
                    pass
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for a in ar.get_assets(unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "HLODLayer")],
                                           package_paths=["/Game"], recursive_paths=True)):
        lay = unreal.load_asset(str(a.package_name))
        L.append("HLODLayer %s" % a.package_name)
        for p in ["layer_type", "hlod_builder_settings", "cell_size", "loading_range", "is_spatially_loaded",
                  "parent_layer", "hlod_actor_class", "hlod_modifier_class", "spatially_loaded"]:
            v = g(lay, p)
            if not str(v).startswith("?"):
                L.append("   %s = %s" % (p, v))
    # actors
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = sub.get_all_level_actors()
    houses = [a for a in acts if a.actor_has_tag("HouseExport")]
    L.append("actors loaded %d, HouseExport %d" % (len(acts), len(houses)))
    from collections import Counter
    c = Counter()
    for a in houses[:20000]:
        c[str(g(a, "hlod_layer"))] += 1
    L.append("house hlod_layer: %s" % dict(c))
    c2 = Counter(a.get_class().get_name() for a in acts)
    L.append("classes: %s" % c2.most_common(25))
    for a in acts:
        if isinstance(a, unreal.PostProcessVolume):
            s = a.get_editor_property("settings")
            L.append("PPV %s unbound=%s" % (a.get_actor_label(), a.get_editor_property("unbound")))
            for p in ["lumen_scene_lighting_quality", "lumen_scene_detail", "lumen_scene_view_distance",
                      "lumen_max_trace_distance", "lumen_final_gather_quality", "lumen_surface_cache_resolution",
                      "override_lumen_scene_view_distance", "override_lumen_max_trace_distance", "override_lumen_scene_detail"]:
                L.append("   %s = %s" % (p, g(s, p)))
    for cv in ["r.Lumen.HardwareRayTracing", "r.GenerateMeshDistanceFields", "r.Lumen.TraceMeshSDFs",
               "r.LumenScene.SurfaceCache.CardMaxTexelDensity", "r.Lumen.TraceMeshSDFs.TraceDistance",
               "r.LumenScene.FarField", "r.LumenScene.FarField.FarFieldDitherScale", "r.Lumen.MaxTraceDistance",
               "wp.Runtime.HLOD", "r.Nanite.ProjectEnabled", "r.RayTracing", "r.Lumen.HardwareRayTracing.LightingMode",
               "r.LumenScene.GlobalSDF.Resolution", "r.Lumen.SceneViewDistance"]:
        try:
            L.append("cvar %s = %s" % (cv, unreal.SystemLibrary.get_console_variable_float_value(cv)))
        except Exception as e:
            L.append("cvar %s ? %s" % (cv, e))
    # mesh nanite?
    sm = unreal.load_asset("/Game/Houses/Meshes/SM_Houses_0000")
    if sm:
        ns = g(sm, "nanite_settings")
        L.append("SM_Houses_0000 nanite enabled = %s ; tris lod0 %s" % (g(ns, "enabled") if not isinstance(ns, str) else ns,
                 sm.get_num_triangles(0) if hasattr(sm, "get_num_triangles") else "?"))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
