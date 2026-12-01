import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump744.txt"
L = []
def bpref(p):
    return T.ref(p + "." + p.split("/")[-1])
try:
    for bp in ("/Game/Menus/WB_Options", "/Game/Menus/WB_MainMenu", "/Game/Menus/SG_TWBSettings"):
        gl = T.call(T.BT, "list_graphs", {"blueprint": bpref(bp)})
        L.append("== %s graphs: %s" % (bp, gl))
    for bp, g in (("/Game/Menus/WB_Options", "EventGraph"),):
        try:
            L.append("== DSL %s %s\n%s" % (bp, g, T.call(T.BT, "read_graph_dsl", {"graph": T.graph(bp, g)})))
        except Exception as e:
            L.append("dsl err %s %s" % (g, e))
    # level info
    w = unreal.EditorLevelLibrary.get_editor_world()
    L.append("world " + w.get_path_name())
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if isinstance(a, unreal.PostProcessVolume):
            L.append("PPV %s tags=%s unbound=%s" % (a.get_name(), list(a.tags), a.get_editor_property("unbound")))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
