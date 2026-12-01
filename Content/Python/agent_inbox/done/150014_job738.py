import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump738.txt"
L = []


def live_names(bp, gname):
    r = T.call(T.BT, "find_nodes", {"graph": T.graph(bp, gname), "title": ""})
    return {x["refPath"] for x in r}


def fix(bp, gname):
    live = live_names(bp, gname)
    pre = "%s.%s:%s." % (bp, bp.split("/")[-1], gname)
    allnodes = [n for n in unreal.ObjectIterator(unreal.EdGraphNode) if n.get_path_name().startswith(pre)]
    ghosts = [n for n in allnodes if n.get_path_name() not in live]
    broke = 0
    for n in allnodes:
        if n.get_path_name() not in live:
            continue
        for p in n.list_all_pins():
            for q in p.list_connected_pins():
                if q.get_owning_node().get_path_name() not in live:
                    p.break_single_pin_link(q)
                    broke += 1
    L.append("%s/%s: live %d, ghosts %d, links to ghosts broken %d" % (bp.split("/")[-1], gname, len(live), len(ghosts), broke))


try:
    for bp, g in (("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry", "ApplySewerView"),
                  ("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Exit", "ApplySewerView"),
                  ("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Exit", "EventGraph")):
        fix(bp, g)
    # the exit's cloud SetVisibility: wire it like the entry (live nodes only)
    for bp in ("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Exit",):
        live = live_names(bp, "ApplySewerView")
        ns = [n for n in unreal.ObjectIterator(unreal.EdGraphNode) if n.get_path_name() in live]
        vis = [n for n in ns if "SetVisibility" in str(n.get_node_title())]
        src = None
        for v in vis:
            for p in v.list_all_pins():
                if str(p.get_pin_name()) == "bNewVisibility" and p.list_connected_pins():
                    src = p.list_connected_pins()[0]
        for v in vis:
            for p in v.list_all_pins():
                if str(p.get_pin_name()) == "bNewVisibility" and not p.list_connected_pins() and src:
                    L.append("exit cloud vis wired: %s" % src.try_create_connection(p))
    for bp in ("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry", "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Exit"):
        a = unreal.load_asset(bp)
        unreal.BlueprintEditorLibrary.compile_blueprint(a)
        L.append("%s status %s" % (bp.split("/")[-1], a.get_editor_property("status")))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
