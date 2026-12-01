import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump783.txt"
L = []
PC = "/Game/ThirdPerson/Blueprints/BP_Master_PC"
try:
    g = unreal.load_object(None, T.graph(PC, "EventGraph")["refPath"])
    nodes = list(BT_.find_nodes(g))
    info = {n.get_path_name(): BT_._get_node_info(n) for n in nodes}
    start = [p for p, ni in info.items() if "IA_Pause" in ni.type_id]
    seen, q = set(), list(start)
    while q:
        p = q.pop(0)
        if p in seen or p not in info:
            continue
        seen.add(p)
        ni = info[p]
        outs = []
        for pin in ni.output_pins:
            for c in pin.connected_pins:
                tp = c.node.get_path_name() if hasattr(c.node, "get_path_name") else str(c.node)
                outs.append("%s->%s.%s" % (pin.name, tp.split(".")[-1], c.index_id))
                q.append(tp)
        ins = []
        for pin in ni.input_pins:
            for c in pin.connected_pins:
                tp = c.node.get_path_name() if hasattr(c.node, "get_path_name") else str(c.node)
                ins.append("%s<-%s" % (pin.name, tp.split(".")[-1]))
                q.append(tp)
            if not pin.connected_pins and pin.value:
                ins.append("%s=%s" % (pin.name, pin.value))
        L.append("%s [%s] in=%s out=%s" % (p.split(".")[-1], ni.type_id, ins, outs))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
