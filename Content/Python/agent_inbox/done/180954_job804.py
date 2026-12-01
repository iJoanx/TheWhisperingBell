import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump804.txt"
L = []
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    flt = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "Blueprint")], package_paths=["/Game"], recursive_paths=True)
    cands = [str(x.package_name) for x in ar.get_assets(flt) if "wallspline" in str(x.asset_name).lower() or str(x.package_name).startswith("/Game/Walls")]
    L.append("candidates: %s" % cands)
    for p in cands:
        bp = unreal.load_asset(p)
        L.append("==== %s parent=%s" % (p, unreal.BlueprintEditorLibrary.get_blueprint_parent_class(bp).get_name() if hasattr(unreal.BlueprintEditorLibrary, "get_blueprint_parent_class") else "?"))
        r = T.ref(p + "." + p.split("/")[-1])
        gl = [g["refPath"].split(":")[-1] for g in T.call(T.BT, "list_graphs", {"blueprint": r})]
        L.append("graphs %s vars %s" % (gl, T.call(T.BT, "list_variables", {"blueprint": r})))
        for gn in gl:
            try:
                L.append("--- %s\n%s" % (gn, T.call(T.BT, "read_graph_dsl", {"graph": T.graph(p, gn)})[:6000]))
            except Exception as e:
                L.append("--- %s err %s" % (gn, str(e)[:200]))
        try:
            cdo = unreal.get_default_object(bp.generated_class())
            comps = unreal.SubobjectDataSubsystem
        except Exception:
            pass
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        cn = a.get_class().get_name()
        if "Wall" in cn or "DoorPair" in cn:
            comps = [(c.get_name(), c.get_class().get_name()) for c in a.get_components_by_class(unreal.SceneComponent)][:40]
            L.append("ACTOR %s (%s) dl=%s comps=%s" % (a.get_actor_label(), cn, [d.get_name() for d in a.get_data_layer_assets()], comps))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L)[:150000])
