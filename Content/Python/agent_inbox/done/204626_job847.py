import unreal
import twbt2 as T
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump847.txt"
L = []
try:
    tags, dls, tagged_no_dl = {}, {}, {}
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        try:
            assets = [d.get_name() for d in (a.get_editor_property("data_layer_assets") or []) if d]
        except Exception:
            assets = []
        for d in assets:
            dls[d] = dls.get(d, 0) + 1
        for t in a.tags:
            t = str(t)
            if t.startswith(("RDL_", "DL_")):
                tags[t] = tags.get(t, 0) + 1
                if not any(t.split("_", 1)[1] in d for d in assets):
                    tagged_no_dl.setdefault(t, []).append("%s(%s)" % (a.get_actor_label(), a.get_class().get_name()))
    L.append("tags: %s" % tags)
    L.append("data layers: %s" % dls)
    for t, v in tagged_no_dl.items():
        L.append("tagged %s but not in matching DL: %d e.g. %s" % (t, len(v), v[:8]))
    L.append("UseEntry:\n" + T.call(T.BT, "read_graph_dsl", {"graph": T.graph("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry", "UseEntry")}))
    for p in ("/Game/Houses/DataLayers/DL_Sewers", "/Game/Levels/DataLayers/DL_Sewers"):
        if unreal.EditorAssetLibrary.does_asset_exist(p):
            L.append("%s exists" % p)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
