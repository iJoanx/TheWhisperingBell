import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
import editor_toolset.toolsets.blueprint as B
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump851.txt"
L = []
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    mats = [str(x.package_name) for x in ar.get_assets(unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "MaterialInstanceConstant")], package_paths=["/Game"], recursive_paths=True)) if "Emissive" in str(x.asset_name)]
    L.append("emissive MIs: %s" % mats)
    for p in ("/Game/ThirdPerson/Blueprints/BP_Master_PC", "/Game/ThirdPerson/Blueprints/CBP_PC_Hope"):
        cdo = unreal.get_default_object(unreal.load_object(None, p + "." + p.split("/")[-1] + "_C"))
        m = cdo.get_editor_property("mesh")
        sk = m.get_editor_property("skeletal_mesh_asset") if m else None
        L.append("%s mesh %s" % (p.split("/")[-1], sk.get_path_name() if sk else None))
        if sk:
            names = [str(sk.get_editor_property("skeleton").get_reference_pose_bone_name(i)) if False else None for i in range(0)]
            sockets = [str(s.get_editor_property("socket_name")) for s in sk.get_active_socket_list()] if hasattr(sk, "get_active_socket_list") else []
            L.append("  sockets %s" % sockets[:40])
            try:
                bones = [str(b) for b in unreal.SkeletalMeshEditorSubsystem.get_bone_names(sk)] if hasattr(unreal, "SkeletalMeshEditorSubsystem") else []
            except Exception:
                bones = []
            if not bones:
                try:
                    bones = [str(m.get_bone_name(i)) for i in range(m.get_num_bones())]
                except Exception as e:
                    bones = ["err %s" % e]
            L.append("  head-ish bones %s" % [b for b in bones if "head" in b.lower() or "neck" in b.lower()][:10])
    B._BlueprintCache._graph_node_types.clear()
    g = T.graph("/Game/ThirdPerson/Blueprints/BP_Master_PC", "EventGraph")
    for f in ("AttachActorToComponent", "SpawnActorStaticMeshActor", "SetStaticMesh", "SetMaterial", "SpawnActorFromClass"):
        L.append("%s: %s" % (f, T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": f, "context_pins": []})[:8]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
