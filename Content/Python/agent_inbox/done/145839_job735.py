import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump735.txt"
ENTRY = "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry"
EXIT = "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Exit"
PC = "/Game/ThirdPerson/Blueprints/BP_Master_PC"
L = []


def nodes(bp, gname):
    pre = "%s.%s:%s." % (bp, bp.split("/")[-1], gname)
    return [n for n in unreal.ObjectIterator(unreal.EdGraphNode) if n.get_path_name().startswith(pre)]


def pin(node, name):
    for p in node.list_all_pins():
        if str(p.get_pin_name()) == name:
            return p
    return None


try:
    # 1) clouds: SetVisibility on the VolumetricCloud components gets (not InSewer) like the other components
    for bp in (ENTRY, EXIT):
        ns = nodes(bp, "ApplySewerView")
        vis = [n for n in ns if "SetVisibility" in str(n.get_node_title())]
        nots = [n for n in ns if "NOT" in str(n.get_node_title()).upper() and "BOOLEAN" in str(n.get_node_title()).upper()]
        fixed = 0
        for v in vis:
            pv = pin(v, "bNewVisibility")
            if pv and not pv.list_connected_pins():
                # use the NOT node that already feeds the other SetVisibility
                src = None
                for v2 in vis:
                    p2 = pin(v2, "bNewVisibility")
                    if p2 and p2.list_connected_pins():
                        src = p2.list_connected_pins()[0]
                if src:
                    ok = src.try_create_connection(pv) if hasattr(src, "try_create_connection") else False
                    fixed += 1 if ok else 0
                    L.append("%s cloud vis wired: %s" % (bp.split("/")[-1], ok))
        T.call(T.BT, "compile_blueprint", {"blueprint": T.ref(bp + "." + bp.split("/")[-1])})

    # 2) T key: the Is Valid before showing the time widget must test TimeReference, not PauseReference
    eg = nodes(PC, "EventGraph")
    tkey = [n for n in eg if n.get_class().get_name() == "K2Node_InputKey" and str(n.get_node_title()) == "T"]
    L.append("T key nodes: %d" % len(tkey))
    # follow: T.Pressed -> GetActorOfClass -> IsValid -> IsValid(PauseReference) ...
    def next_exec(n, out_name):
        p = pin(n, out_name)
        return p.list_connected_pins()[0].get_owning_node() if p and p.list_connected_pins() else None
    n1 = next_exec(tkey[0], "Pressed")
    n2 = next_exec(n1, "then")
    n3 = next_exec(n2, "Is Valid")
    L.append("chain: %s -> %s -> %s" % (n1.get_node_title(), n2.get_node_title(), n3.get_node_title()))
    inp = pin(n3, "InputObject")
    cur = inp.list_connected_pins()[0]
    L.append("Is Valid currently checks: %s.%s" % (cur.get_owning_node().get_node_title(), cur.get_pin_name()))
    # the TimeReference getter already used by this chain (feeds AddToViewport / RemoveFromParent of the time widget)
    tget = [n for n in eg if n.get_class().get_name() == "K2Node_VariableGet" and "TimeReference" in str(n.get_node_title())]
    L.append("TimeReference getters: %d" % len(tget))
    if "PauseReference" in str(cur.get_owning_node().get_node_title()) and tget:
        out = pin(tget[0], "TimeReference")
        ok = out.try_create_connection(inp)
        now = inp.list_connected_pins()
        L.append("rewired: %s -> now checks %s" % (ok, [str(q.get_owning_node().get_node_title()) for q in now]))
        old = cur.get_owning_node()
        if not any(p.list_connected_pins() for p in old.list_all_pins()):
            T.call(T.BT, "delete_node", {"node": T.ref(old.get_path_name())})
            L.append("removed the now unused PauseReference getter")
    L.append("compile PC: %s" % T.call(T.BT, "compile_blueprint", {"blueprint": T.ref(PC + ".BP_Master_PC")}))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
