import unreal
import twbt2 as T
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump844.txt"
L = []
try:
    for PC in ("/Game/ThirdPerson/Blueprints/BP_Master_PC", "/Game/ThirdPerson/Blueprints/CBP_PC_Hope"):
        g = unreal.load_object(None, T.graph(PC, "EventGraph")["refPath"])
        nodes = list(BT_.find_nodes(g))
        info = {n.get_path_name(): (n, BT_._get_node_info(n)) for n in nodes}
        start = [p for p, (n, ni) in info.items() if "Custom|S_Roll" in ni.type_id or "Custom|MC_Roll" in ni.type_id]
        L.append("== %s roll/crouch events: %d, total nodes %d" % (PC.split("/")[-1], len(start), len(nodes)))
        seen, q = set(), list(start)
        while q:
            p = q.pop(0)
            if p in seen or p not in info:
                continue
            seen.add(p)
            n, ni = info[p]
            outs = []
            for pin in ni.output_pins:
                for c in pin.connected_pins:
                    tp = c.node.get_path_name()
                    outs.append("%s->%s" % (pin.name, tp.split(".")[-1]))
                    if True:
                        q.append(tp)
            ins = ["%s=%s" % (pin.name, pin.value) for pin in ni.input_pins if pin.value and not pin.connected_pins]
            for pin in ni.input_pins:
                for c in pin.connected_pins:
                    q.append(c.node.get_path_name())
            L.append("  %s [%s] %s %s" % (n.get_name(), ni.type_id, ins, outs))
        # anything with "Roll" in the whole graph
        for p, (n, ni) in info.items():
            if "Roll" in ni.type_id and p not in seen:
                L.append("  other roll node %s [%s]" % (n.get_name(), ni.type_id))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(L)[:40000])
