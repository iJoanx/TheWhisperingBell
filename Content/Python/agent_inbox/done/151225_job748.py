import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump748.txt"
L = []
WO = "/Game/Menus/WB_Options"
SG = "/Game/Menus/SG_TWBSettings"
def bpref(p):
    return T.ref(p + "." + p.split("/")[-1])

def live(bp, g):
    return [n["refPath"] for n in T.call(T.BT, "find_nodes", {"graph": T.graph(bp, g), "title": ""})]

def clear(bp, g):
    for p in live(bp, g):
        if "FunctionEntry" in p or "FunctionResult" in p:
            continue
        T.call(T.BT, "delete_node", {"node": T.ref(p)})

try:
    L.append("SG graph types: %s" % T.call(T.BT, "find_node_types", {"graph": T.graph(SG, "EventGraph"), "type_id_filter": "DitherIndex", "context_pins": []}))
    if "LoadDither" not in str(T.call(T.BT, "list_graphs", {"blueprint": bpref(WO)})):
        T.call(T.BT, "add_function_graph", {"blueprint": bpref(WO), "graph_name": "LoadDither"})
    g = T.graph(WO, "LoadDither")
    L.append("WO LoadDither types cast: %s" % T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": "SG_TWB", "context_pins": []}))
    L.append("WO LoadDither types dither: %s" % T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": "DitherIndex", "context_pins": []}))
    cands = [
        '(Utilities|Casting|CastToSG_TWBSettings (SaveGame|LoadGamefromSlot "TWBSettings" 0)\n      (:then (Variables|Default|SetResolutionindex (Variables|Default|GetDitherIndex _assg_twbsettings))))',
        '(Utilities|Casting|CastToSG_TWBSettings (SaveGame|LoadGamefromSlot "TWBSettings" 0)\n      (:then (Variables|Default|SetResolutionindex (Variables|SG_TWBSettings|GetDitherIndex _assg_twbsettings))))',
    ]
    for i, c in enumerate(cands):
        code = '(fn LoadDither ()\n  (Variables|Default|SetResolutionindex 2)\n  (if (SaveGame|DoesSaveGameExist "TWBSettings" 0)\n    (bind _assg_twbsettings ' + c + ')))'
        clear(WO, "LoadDither")
        try:
            T.call(T.BT, "write_graph_dsl", {"graph": g, "code": code})
            L.append("cand %d OK" % i)
            L.append(T.call(T.BT, "read_graph_dsl", {"graph": g}))
            break
        except Exception as e:
            L.append("cand %d fail: %s" % (i, str(e)[:800]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
