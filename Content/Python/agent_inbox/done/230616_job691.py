import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump691.txt"
L = []
try:
    lib = unreal.WorldPartitionBlueprintLibrary
    for f in ["get_actor_descs", "load_actors", "unload_actors"]:
        L.append("WPBL.%s %s" % (f, hasattr(lib, f)))
    ses = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for f in ["get_lod_build_settings", "set_lod_build_settings", "get_lod_count"]:
        L.append("SMES.%s %s" % (f, hasattr(ses, f)))
    bs = unreal.MeshBuildSettings()
    L.append("MeshBuildSettings.use_full_precision_u_vs = %s" % bs.get_editor_property("use_full_precision_u_vs"))
    descs = lib.get_actor_descs()
    L.append("actor descs %d" % len(descs))
    d = descs[0]
    for p in ("native_class", "actor_class", "class_", "guid", "name", "label"):
        try: L.append("  desc.%s = %s" % (p, d.get_editor_property(p)))
        except Exception as e: L.append("  desc.%s ? %s" % (p, e))
    n = 0
    for d in descs:
        try:
            if "WorldPartitionHLOD" in str(d.get_editor_property("native_class")): n += 1
        except Exception:
            pass
    L.append("HLOD descs: %d" % n)
    # mask textures present?
    miss = 0
    for w in ["Sea", "North", "Castle", "Trades", "South", "Dock", "CODD", "Field"]:
        for s in range(1, 5):
            for slot in ["BottomFloor", "TopSpecial1", "TopSpecial2", "GableFlat"]:
                if not unreal.EditorAssetLibrary.does_asset_exist("/Game/Houses/Source/Atlas_%s_%02d/T_Mask_%s" % (w, s, slot)):
                    miss += 1
    L.append("sample mask textures missing: %d" % miss)
    a = unreal.load_asset("/Game/Houses/MaskArray")
    L.append("Texture2DArray has post_edit_change: %s" % hasattr(a, "post_edit_change"))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
