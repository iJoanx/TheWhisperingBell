import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump741.txt"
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
    raise RuntimeError("%s has no pin %s (has %s)" % (node.get_node_title(), name, [str(p.get_pin_name()) for p in node.list_all_pins()]))


def mk(gr, tid, x, y):
    r = T.call(T.BT, "create_node", {"graph": gr, "type_id": tid, "pos": {"x": x, "y": y}})
    return unreal.find_object(None, r["refPath"])


def link(a, ap, b, bp_):
    ok = pin(a, ap).try_create_connection(pin(b, bp_))
    if not ok:
        raise RuntimeError("could not connect %s.%s -> %s.%s" % (a.get_node_title(), ap, b.get_node_title(), bp_))


try:
    for g in ("Get Teleport Trace", "GetTeleportTraceCapsule"):
        gr = T.graph(HOPE, g)
        ns = live(HOPE, g)
        getr = [n for n in ns if "TeleportRange" in str(n.get_node_title()) and n.get_class().get_name() == "K2Node_VariableGet"][0]
        mul = pin(getr, "TeleportRange").list_connected_pins()[0].get_owning_node()
        pos = mul.get_node_pos()
        x0, y0 = pos.x - 900, pos.y + 250
        cam = mk(gr, "Game|GetPlayerCameraManager", x0, y0)
        camloc = mk(gr, "Transformation|GetActorLocation", x0 + 250, y0)
        selfloc = mk(gr, "Transformation|GetActorLocation", x0 + 250, y0 + 110)
        dist = mk(gr, "Math|Vector|Distance(Vector)", x0 + 500, y0 + 40)
        fc = mk(gr, "Variables|Camera|GetFollowCamera", x0 + 250, y0 + 220)
        act = mk(gr, "Components|Activation|IsActive", x0 + 500, y0 + 220)
        sel = mk(gr, "Math|Float|SelectFloat", x0 + 750, y0 + 100)
        add = mk(gr, "Utilities|Operators|Add", x0 + 950, y0 + 40)
        link(cam, "ReturnValue", camloc, "self")
        link(camloc, "ReturnValue", dist, "V1")
        link(selfloc, "ReturnValue", dist, "V2")
        link(fc, "FollowCamera", act, "self")
        link(dist, "ReturnValue", sel, "A")
        link(act, "ReturnValue", sel, "bPickA")
        # B of the select stays at its default 0
        link(getr, "TeleportRange", add, "A")
        link(sel, "ReturnValue", add, "B")
        # the multiply now takes TeleportRange + (third person ? camera distance : 0)
        mb = pin(mul, "B")
        for q in list(mb.list_connected_pins()):
            mb.break_single_pin_link(q)
        link(add, "ReturnValue", mul, "B")
        L.append("%s: wired (mul B now <- %s)" % (g, [str(q.get_owning_node().get_node_title()) for q in mb.list_connected_pins()]))
    a = unreal.load_asset(HOPE)
    unreal.BlueprintEditorLibrary.compile_blueprint(a)
    L.append("CBP_PC_Hope status %s" % a.get_editor_property("status"))
    L.append(T.call(T.BT, "read_graph_dsl", {"graph": T.graph(HOPE, "GetTeleportTraceCapsule")})[:1500])
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
