import unreal, time
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s): out.append(str(s))
try:
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    try:
        if les.is_in_play_in_editor():
            les.editor_request_end_play(); log("ended the play session")
        else:
            log("no play session running")
    except Exception as e:
        log("end play: %s" % e)
    SL = unreal.SystemLibrary
    for cv in ("r.RayTracing", "r.RayTracing.Enable", "r.RayTracing.UseReferenceBasedResidency", "r.RayTracing.NumAlwaysResidentLODs",
               "r.RayTracing.ResidentGeometryMemoryPoolSizeInMB", "r.RayTracing.OnDemandGeometryBuffersStreaming",
               "r.RayTracing.Geometry.StaticMeshes", "r.RayTracing.Geometry.InstancedStaticMeshes", "r.RayTracing.Geometry.HierarchicalInstancedStaticMeshes",
               "r.RayTracing.Nanite.Mode", "r.RayTracing.Geometry.NaniteProxies", "r.Lumen.HardwareRayTracing", "r.RayTracing.Culling",
               "r.RayTracing.Culling.Radius", "r.RayTracing.Geometry.SupportSkeletalMeshes", "r.RayTracing.Geometry.Landscape", "r.HLOD"):
        try:
            log("cvar %s = %s" % (cv, SL.get_console_variable_float_value(cv)))
        except Exception as e:
            log("cvar %s ?" % cv)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for cmd in ("rhi.DumpMemory", "rhi.DumpResourceMemory", "r.RayTracing.DumpGeometries", "r.RayTracing.Geometry.Dump"):
        try:
            SL.execute_console_command(world, cmd)
        except Exception as e:
            log("cmd %s: %s" % (cmd, e))
    # loaded static mesh components: what takes part in ray tracing
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    cats = {}
    seen_mesh = {}
    ncomp = 0
    for a in acts:
        try:
            comps = a.get_components_by_class(unreal.StaticMeshComponent)
        except Exception:
            continue
        for c in comps:
            sm = c.get_editor_property("static_mesh")
            if sm is None:
                continue
            ncomp += 1
            try:
                vis_rt = c.get_editor_property("visible_in_ray_tracing")
            except Exception:
                vis_rt = None
            nm = sm.get_name()
            cls = a.get_class().get_name()
            if nm.startswith("SM_Houses_Block"): cat = "house blocks"
            elif nm.startswith("SM_Tower") or "Tower" in nm: cat = "towers"
            elif "HLOD" in nm or "HLOD" in cls: cat = "HLOD"
            elif "Sewer" in nm or "sewer" in nm.lower(): cat = "sewers"
            elif "Mount" in nm or "Terrain" in nm or "Ground" in nm: cat = "terrain/mount"
            elif "Wall" in nm: cat = "walls"
            elif "Dock" in nm: cat = "docks"
            else: cat = "other"
            k = (cat)
            e = cats.setdefault(k, {"components": 0, "rt_visible": 0, "unique_meshes": 0, "tris_lowest_lod_unique": 0, "tris_lod0_unique": 0, "nanite": 0})
            e["components"] += 1
            if vis_rt: e["rt_visible"] += 1
            if nm not in seen_mesh:
                seen_mesh[nm] = 1
                e["unique_meshes"] += 1
                try:
                    nl = sm.get_num_lods()
                    e["tris_lod0_unique"] += sm.get_num_triangles(0)
                    e["tris_lowest_lod_unique"] += sm.get_num_triangles(max(nl - 1, 0))
                except Exception:
                    pass
                try:
                    if sm.get_editor_property("nanite_settings").enabled: e["nanite"] += 1
                except Exception:
                    pass
    log("static mesh components loaded: %d, unique meshes: %d" % (ncomp, len(seen_mesh)))
    for k, e in sorted(cats.items(), key=lambda kv: -kv[1]["tris_lowest_lod_unique"]):
        log("%-14s %s" % (k, e))
except Exception:
    import traceback; log(traceback.format_exc()[-2000:])
open(D + "dump675.txt", "w").write("\n".join(out) + "\ndone\n")
