import unreal, re
import twbt2 as T
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump855.txt"
L = []
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    bps = [str(x.package_name) for x in ar.get_assets(unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "Blueprint")], package_paths=["/Game"], recursive_paths=True))]
    hits = [p for p in bps if re.search(r"(?i)sewer|manhole|ladder|hatch|drain|grate|shaft", p)]
    L.append("BPs: %s" % hits)
    # who calls into the sewer view / data layers besides the entry & exit
    for p in hits:
        r = T.ref(p + "." + p.split("/")[-1])
        try:
            gl = [g["refPath"].split(":")[-1] for g in T.call(T.BT, "list_graphs", {"blueprint": r})]
        except Exception:
            continue
        txt = ""
        for gn in gl:
            try:
                txt += T.call(T.BT, "read_graph_dsl", {"graph": T.graph(p, gn)})
            except Exception:
                pass
        L.append("== %s graphs=%s interact=%s applyview=%s teleport=%s datalayer=%s" % (p, gl, "OnInteract" in txt, "ApplySewerView" in txt, "SetActorLocation" in txt or "Teleport" in txt, "DataLayer" in txt))
    # placed instances (World Partition actor descriptors, loaded or not)
    try:
        world = unreal.EditorLevelLibrary.get_editor_world()
        descs = unreal.WorldPartitionBlueprintLibrary.get_actor_descs()
        cnt = {}
        for d in descs:
            cn = str(d.native_class) if hasattr(d, "native_class") else str(d.get_editor_property("actor_class"))
            if re.search(r"(?i)sewer|manhole|ladder|hatch", cn):
                cnt[cn] = cnt.get(cn, 0) + 1
        L.append("placed: %s" % cnt)
    except Exception as e:
        L.append("descs err %s" % e)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(L))
