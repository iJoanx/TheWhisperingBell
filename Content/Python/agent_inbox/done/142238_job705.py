import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump705.txt"
L = []
try:
    bp = unreal.load_asset("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry")
    L.append("bp %s" % bp)
    nodes = [n for n in unreal.ObjectIterator(unreal.EdGraphNode) if "BP_WB_Sewer_Entry" in n.get_path_name()]
    L.append("nodes %d" % len(nodes))
    n0 = nodes[0] if nodes else None
    if n0:
        L.append("dir: " + ", ".join(x for x in dir(n0) if not x.startswith("_"))[:3000])
    for n in nodes[:80]:
        info = n.get_class().get_name()
        for p in ("function_reference", "node_comment", "custom_function_name", "event_reference", "variable_reference",
                  "input_key", "data_layer_asset"):
            try:
                v = n.get_editor_property(p)
                info += " | %s=%s" % (p, v)
            except Exception:
                pass
        L.append("  " + info)
    # can objects export text?
    for fn in ("export_text",):
        L.append("has %s: %s" % (fn, hasattr(n0, fn)))
    L.append("unreal has: " + ", ".join(x for x in dir(unreal) if "Blueprint" in x and ("Library" in x or "Subsystem" in x)))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
