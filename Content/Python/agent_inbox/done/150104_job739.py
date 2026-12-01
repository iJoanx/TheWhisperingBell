import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump739.txt"
PC = "/Game/ThirdPerson/Blueprints/BP_Master_PC"
HOPE = "/Game/ThirdPerson/Blueprints/CBP_PC_Hope"
L = []


def live(bp, gname):
    r = T.call(T.BT, "find_nodes", {"graph": T.graph(bp, gname), "title": ""})
    paths = {x["refPath"] for x in r}
    return [n for n in unreal.ObjectIterator(unreal.EdGraphNode) if n.get_path_name() in paths]


def pin(node, name):
    for p in node.list_all_pins():
        if str(p.get_pin_name()) == name:
            return p
    return None


try:
    # ---- T key fix (live nodes only)
    eg = live(PC, "EventGraph")
    tkey = [n for n in eg if n.get_class().get_name() == "K2Node_InputKey" and str(n.get_node_title()) == "T"][0]
    def nxt(n, o):
        p = pin(n, o)
        return p.list_connected_pins()[0].get_owning_node() if p and p.list_connected_pins() else None
    n3 = nxt(nxt(nxt(tkey, "Pressed"), "then"), "Is Valid")
    inp = pin(n3, "InputObject")
    cur = inp.list_connected_pins()[0]
    L.append("T: Is Valid checks %s" % cur.get_owning_node().get_node_title())
    if "PauseReference" in str(cur.get_owning_node().get_node_title()):
        # the TimeReference getter that this same chain already uses
        tget = None
        for n in eg:
            if n.get_class().get_name() == "K2Node_VariableGet" and "TimeReference" in str(n.get_node_title()):
                tget = n
        old = cur.get_owning_node()
        inp.break_single_pin_link(cur)
        ok = pin(tget, "TimeReference").try_create_connection(inp)
        L.append("T: rewired to TimeReference: %s, now %s" % (ok, [str(q.get_owning_node().get_node_title()) for q in inp.list_connected_pins()]))
        if not any(p.list_connected_pins() for p in old.list_all_pins()):
            T.call(T.BT, "delete_node", {"node": T.ref(old.get_path_name())})
    a = unreal.load_asset(PC)
    unreal.BlueprintEditorLibrary.compile_blueprint(a)
    L.append("BP_Master_PC status %s" % a.get_editor_property("status"))

    # ---- Hope: where does TeleportRange go?
    for g in ("Get Teleport Trace", "GetTeleportTraceCapsule"):
        for n in live(HOPE, g):
            if "TeleportRange" in str(n.get_node_title()):
                for p in n.list_all_pins():
                    for q in p.list_connected_pins():
                        on = q.get_owning_node()
                        L.append("%s: %s.%s -> %s '%s'.%s" % (g, n.get_name(), p.get_pin_name(), on.get_name(), on.get_node_title(), q.get_pin_name()))
                        for p2 in on.list_all_pins():
                            L.append("      pin %s %s -> %s" % (p2.get_pin_name(), p2.get_pin_type_display_string(), ["%s '%s'" % (r.get_owning_node().get_name(), r.get_owning_node().get_node_title()) for r in p2.list_connected_pins()]))
    gr = T.graph(HOPE, "Get Teleport Trace")
    for flt in ("Distance", "IsActive", "GetFollowCamera", "Select", "float+float", "Float|Add"):
        r = T.call(T.BT, "find_node_types", {"graph": gr, "type_id_filter": flt, "context_pins": []})
        L.append("types %s: %s" % (flt, [x for x in r][:12]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
