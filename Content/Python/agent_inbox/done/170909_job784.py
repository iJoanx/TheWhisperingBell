import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump784.txt"
L = []
PC = "/Game/Menus/WB_MainMenu"
try:
    g = unreal.load_object(None, T.graph(PC, "EventGraph")["refPath"])
    nodes = list(BT_.find_nodes(g))
    info = {n.get_path_name(): BT_._get_node_info(n) for n in nodes}
    start = [p for p, ni in info.items() if ("AnyKey" in ni.type_id or "EventConstruct" in ni.type_id)]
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
try:
    rv = T.call(T.BT, "read_graph_dsl", {"graph": T.graph("/Game/Menus/WB_MainMenu", "RevealMenu")})
    w = unreal.load_object(None, "/Game/Menus/WB_MainMenu.WB_MainMenu:WidgetTree.ScaleBoxLogo")
    extra = "\n" + rv + "\nlogo vis=%s opacity=%s" % (w.get_editor_property("visibility"), w.get_editor_property("render_opacity"))
    wbp = unreal.load_asset("/Game/Menus/WB_MainMenu")
    for a in wbp.get_editor_property("animations"):
        extra += "\nanim %s" % a.get_name()
        for b in a.get_editor_property("animation_bindings"):
            extra += "\n  binding %s" % b.get_editor_property("widget_name")
            for t in b.get_editor_property("tracks") if hasattr(b, "tracks") else []:
                extra += " track %s" % t
    open(OUT, "a", encoding="utf-8").write(extra)
except Exception:
    import traceback; open(OUT, "a", encoding="utf-8").write("\nERR2 " + traceback.format_exc())
