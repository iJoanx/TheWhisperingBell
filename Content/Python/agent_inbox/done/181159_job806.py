import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump806.txt"
L = []
def f(v):
    return "(%.0f,%.0f,%.0f)" % (v.x, v.y, v.z)
try:
    ws = [a for a in unreal.EditorLevelLibrary.get_all_level_actors() if a.get_class().get_name() == "BP_WallSpline_C"]
    a = [w for w in ws if w.get_actor_label() == "BP_WallSpline30"][0]
    for b in a.get_editor_property("DoorBoxes"):
        o, e, r = unreal.SystemLibrary.get_component_bounds(b)
        L.append("%s cls=%s rel=%s world=%s bounds_origin=%s extent=%s attach=%s mob=%s" % (
            b.get_name(), b.get_class().get_name(), f(b.get_editor_property("relative_location")), f(b.get_world_location()), f(o), f(e),
            b.get_attach_parent().get_name() if b.get_attach_parent() else None, b.get_editor_property("mobility")))
        if isinstance(b, unreal.InstancedStaticMeshComponent):
            L.append("  instances %d" % b.get_instance_count())
    # construction script / UseDoorNet node-level dump (the decompiler output looked lossy)
    for gn in ("UserConstructionScript", "UseDoorNet"):
        g = unreal.load_object(None, T.graph("/Game/Walls/BP_WallSpline", gn)["refPath"])
        ns = list(BT_.find_nodes(g))
        L.append("---- %s nodes=%d" % (gn, len(ns)))
        for n in ns:
            ni = BT_._get_node_info(n)
            outs = ["%s->%s" % (p.name, ",".join(c.node.get_name() for c in p.connected_pins)) for p in ni.output_pins if p.connected_pins]
            ins = ["%s=%s" % (p.name, p.value) for p in ni.input_pins if p.value and not p.connected_pins]
            L.append("%s [%s] %s %s" % (n.get_name(), ni.type_id, ins, outs))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L)[:120000])
