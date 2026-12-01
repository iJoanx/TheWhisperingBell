import unreal, json, importlib, re
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump782.txt"
L = []
PC = "/Game/ThirdPerson/Blueprints/BP_Master_PC"
try:
    for gn in [g["refPath"].split(":")[-1] for g in T.call(T.BT, "list_graphs", {"blueprint": T.ref(PC + ".BP_Master_PC")})]:
        try:
            d = T.call(T.BT, "read_graph_dsl", {"graph": T.graph(PC, gn)})
        except Exception as e:
            continue
        for m in re.finditer(r"\(event [^\n]*\n(?:(?!\n\(event ).)*", d, re.S):
            blk = m.group(0)
            if "Pause" in blk or "WB_Options" in blk:
                L.append("== %s\n%s" % (gn, blk[:3000]))
    w = unreal.load_object(None, "/Game/Menus/WB_Pause.WB_Pause:WidgetTree")
    d = T.call(T.UMG, "GetWidgetDescription", {"widgetBlueprint": T.ref("/Game/Menus/WB_Pause.WB_Pause"), "maxDepth": 1})
    L.append(d["description"][:1500])
    L.append(T.call(T.BT, "read_graph_dsl", {"graph": T.graph("/Game/Menus/WB_Pause", "EventGraph")})[:400])
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
