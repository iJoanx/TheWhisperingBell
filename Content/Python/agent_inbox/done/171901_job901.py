import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump901.txt"
L = []
def props(o, names):
    out = []
    for n in names:
        try: out.append("%s=%s" % (n, o.get_editor_property(n)))
        except Exception: pass
    return ", ".join(out)
try:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    for p in ("/Game/Levels/PersistentLevel_HLODLayer_Instanced", "/Game/Levels/PersistentLevel_HLODLayer_Merged"):
        h = unreal.load_asset(p)
        L.append("%s: %s" % (p.split("/")[-1], props(h, ("layer_type", "is_spatially_loaded", "cell_size", "loading_range", "parent_layer", "hlod_builder_settings", "hlod_actor_class"))))
        try:
            bs = h.get_editor_property("hlod_builder_settings")
            L.append("   builder: %s" % props(bs, ("mesh_merge_settings", "mesh_approximation_settings", "hlod_material", "mesh_simplify_settings", "target_screen_size")))
        except Exception: pass
    # a street actor: data layers, mesh, bounds
    dles = unreal.get_editor_subsystem(unreal.DataLayerEditorSubsystem)
    streets = [a for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.StaticMeshActor) if "street" in a.get_actor_label().lower()]
    if streets:
        a = streets[0]
        try: L.append("street data layers: %s" % [d.get_data_layer_short_name() for d in dles.get_data_layer_instances(a.get_editor_property("data_layer_assets")) ] )
        except Exception as e:
            try: L.append("street data layer assets: %s" % a.get_editor_property("data_layer_assets"))
            except Exception as e2: L.append("dl err %s / %s" % (e, e2))
        c = a.static_mesh_component; m = c.static_mesh
        o, ext = a.get_actor_bounds(False)
        L.append("street mesh %s  extent %s  material %s" % (m.get_path_name(), ext, [s.material_interface.get_path_name() if s.material_interface else None for s in m.static_materials]))
        L.append("street component: %s" % props(c, ("visible", "hidden_in_game", "cast_shadow", "ld_max_draw_distance", "cached_max_draw_distance", "never_distance_cull")))
    # HLOD actors present
    hl = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.WorldPartitionHLOD)
    L.append("HLOD actors loaded in editor: %d" % len(hl))
    seen = {}
    for a in hl:
        lab = a.get_actor_label()
        meshes = set()
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if c.static_mesh: meshes.add(c.static_mesh.get_name())
        key = lab.split("_")[0] if lab else "?"
        streetish = [x for x in meshes if "street" in x.lower() or "road" in x.lower() or "ground" in x.lower()]
        seen.setdefault("total", 0); seen["total"] += 1
        if streetish: seen.setdefault("with_street", 0); seen["with_street"] += 1
        if len(L) < 40:
            L.append("  %s  meshes %d  e.g. %s  street-ish %s" % (lab, len(meshes), sorted(meshes)[:3], streetish[:2]))
    L.append("HLOD summary %s" % seen)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
