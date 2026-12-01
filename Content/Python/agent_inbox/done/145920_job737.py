import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump737.txt"
ENTRY = "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry"
L = []
try:
    pre = ENTRY + ".BP_WB_Sewer_Entry:ApplySewerView."
    ns = [n for n in unreal.ObjectIterator(unreal.EdGraphNode) if n.get_path_name().startswith(pre)]
    L.append("nodes in ApplySewerView: %d" % len(ns))
    for n in ns:
        t = str(n.get_node_title())
        if "SetVisibility" in t or "NOT" in t.upper():
            L.append("%s '%s'" % (n.get_name(), t))
            for p in n.list_all_pins():
                c = p.list_connected_pins()
                L.append("    %s -> %s" % (p.get_pin_name(), ["%s.%s" % (q.get_owning_node().get_name(), q.get_pin_name()) for q in c]))
    # all graphs of the blueprint: any stray nodes elsewhere?
    for gname in ("UseEntry", "EventGraph"):
        p2 = ENTRY + ".BP_WB_Sewer_Entry:%s." % gname
        L.append("%s nodes: %d" % (gname, len([n for n in unreal.ObjectIterator(unreal.EdGraphNode) if n.get_path_name().startswith(p2)])))
    # compile with the engine and read the log of the compile
    bp = unreal.load_asset(ENTRY)
    try:
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        L.append("BlueprintEditorLibrary.compile_blueprint ok, status=%s" % bp.get_editor_property("status"))
    except Exception as e:
        L.append("compile exc %s" % e)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
