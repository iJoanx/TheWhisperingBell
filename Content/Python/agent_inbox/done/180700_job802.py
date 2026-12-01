import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump802.txt"
L = []
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    flt = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "Blueprint")], package_paths=["/Game"], recursive_paths=True)
    cands = [str(x.package_name) for x in ar.get_assets(flt) if any(k in str(x.asset_name).lower() for k in ("door", "gate", "teleport", "portal"))]
    L.append("candidates: %s" % cands)
    for p in cands:
        r = T.ref(p + "." + p.split("/")[-1])
        try:
            gl = [g["refPath"].split(":")[-1] for g in T.call(T.BT, "list_graphs", {"blueprint": r})]
            L.append("==== %s graphs %s vars %s" % (p, gl, T.call(T.BT, "list_variables", {"blueprint": r})))
            for gn in gl:
                try:
                    d = T.call(T.BT, "read_graph_dsl", {"graph": T.graph(p, gn)})
                    L.append("--- %s\n%s" % (gn, d[:4000]))
                except Exception as e:
                    L.append("--- %s err %s" % (gn, str(e)[:200]))
        except Exception as e:
            L.append("%s err %s" % (p, str(e)[:200]))
    # placed instances in the loaded level
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        cn = a.get_class().get_name().lower()
        if any(k in cn for k in ("door", "gate", "teleport", "portal")):
            dls = [d.get_name() for d in a.get_data_layer_assets()] if hasattr(a, "get_data_layer_assets") else []
            L.append("ACTOR %s (%s) loc=%s rot=%s dl=%s" % (a.get_actor_label(), a.get_class().get_name(), a.get_actor_location(), a.get_actor_rotation(), dls))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L)[:120000])
