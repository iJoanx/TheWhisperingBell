import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump736.txt"
HOPE = "/Game/ThirdPerson/Blueprints/CBP_PC_Hope"
L = []
try:
    for g in ("Get Teleport Trace", "GetTeleportTraceCapsule", "Get Display Destination", "DoTeleport"):
        try:
            L.append("==== %s\n%s" % (g, T.call(T.BT, "read_graph_dsl", {"graph": T.graph(HOPE, g)})))
        except Exception as e:
            L.append("==== %s: %s" % (g, e))
    L.append("graphs: %s" % T.call(T.BT, "list_graphs", {"blueprint": T.ref(HOPE + ".CBP_PC_Hope")}))
    L.append("vars: %s" % T.call(T.BT, "list_variables", {"blueprint": T.ref(HOPE + ".CBP_PC_Hope")}))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
