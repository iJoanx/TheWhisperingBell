import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump762.txt"
L = []
WO = "/Game/Menus/WB_Options"
wr = T.ref(WO + ".WB_Options")
def clear(bp, g):
    for n in T.call(T.BT, "find_nodes", {"graph": T.graph(bp, g), "title": ""}):
        p = n["refPath"]
        if "FunctionEntry" in p or "FunctionResult" in p:
            continue
        T.call(T.BT, "delete_node", {"node": n})
try:
    g = T.graph(WO, "SaveDither")
    L.append("before:\n" + T.call(T.BT, "read_graph_dsl", {"graph": g}))
    r = T.call(T.BT, "get_node_type_pins", {"graph": g, "type_id": "Class|SGTWBSettings|SetDitherIndex"})
    L.append("set pins in: %s" % [(p["name"], p["type_id"]) for p in r["input_pins"]])
    T.call(T.BT, "delete_node", {"node": r["node"]})
    ins = [p["name"] for p in r["input_pins"] if p["type_id"] != "Exec"]
    tgt = [n for n in ins if n.lower() in ("self", "target")][0]
    val = [n for n in ins if n != tgt][0]
    code = """(fn SaveDither ()
  (bind _assg_twbsettings (Utilities|Casting|CastToSG_TWBSettings (SaveGame|CreateSaveGameObject "/Game/Menus/SG_TWBSettings.SG_TWBSettings_C"))
    (:then
      (Class|SGTWBSettings|SetDitherIndex :%s _assg_twbsettings :%s (Variables|Default|GetResolutionindex))
      (SaveGame|SaveGametoSlot _assg_twbsettings "TWBSettings" 0))))""" % (tgt, val)
    clear(WO, "SaveDither")
    try:
        T.call(T.BT, "write_graph_dsl", {"graph": g, "code": code})
    except Exception as e:
        L.append("write SaveDither: %s" % str(e)[:800])
    L.append("compile: %s" % T.call(T.BT, "compile_blueprint", {"blueprint": wr}))
    for gn in ("LoadDither", "SaveDither", "EventGraph"):
        L.append("---- %s\n%s" % (gn, T.call(T.BT, "read_graph_dsl", {"graph": T.graph(WO, gn)})))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
