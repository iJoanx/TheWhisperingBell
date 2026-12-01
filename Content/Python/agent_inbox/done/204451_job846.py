import unreal
import twbt2 as T
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump846.txt"
L = []
try:
    for bp in ("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry", "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Exit"):
        L.append("== %s graphs %s" % (bp, [g["refPath"].split(":")[-1] for g in T.call(T.BT, "list_graphs", {"blueprint": T.ref(bp + "." + bp.split("/")[-1])})]))
        L.append(T.call(T.BT, "read_graph_dsl", {"graph": T.graph(bp, "ApplySewerView")}))
        L.append(T.call(T.BT, "read_graph_dsl", {"graph": T.graph(bp, "EventGraph")}))
    tags = {}
    dls = {}
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        for t in a.tags:
            if str(t).startswith("RDL_") or str(t).startswith("DL_"):
                tags[str(t)] = tags.get(str(t), 0) + 1
        for d in a.get_data_layer_assets():
            dls[d.get_name()] = dls.get(d.get_name(), 0) + 1
    L.append("tags in loaded actors: %s" % tags)
    L.append("data layers in loaded actors: %s" % dls)
    for n in ("DL_Sewers",):
        for p in unreal.EditorAssetLibrary.list_assets("/Game", True, False):
            if p.split(".")[-1] == n:
                a = unreal.load_asset(p)
                L.append("%s at %s type=%s" % (n, p, a.get_editor_property("data_layer_type")))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
