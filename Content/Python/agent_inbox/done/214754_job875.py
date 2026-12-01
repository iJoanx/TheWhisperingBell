import unreal, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump875.txt"
L = []
try:
    gref = T.graph("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry", "EventGraph")
    g = unreal.load_object(None, gref["refPath"])
    for decl in (None, unreal.DataLayerSubsystem.static_class(), unreal.DataLayerManager.static_class()):
        for tid in ("DataLayers|SetDataLayerRuntimeState", "WorldSubsystems|GetDataLayerSubsystem", "DataLayers|SetDataLayerRuntimeStatebyLabel"):
            try:
                n = BT_.create_node(g, tid, unreal.IntPoint(0, 9000), decl) if decl else BT_.create_node(g, tid, unreal.IntPoint(0, 9000))
                if n is None:
                    L.append("%s decl=%s -> None" % (tid, decl.get_name() if decl else None)); continue
                ni = BT_._get_node_info(n)
                fr = ""
                try:
                    fr = str(n.get_editor_property("function_reference"))
                except Exception:
                    pass
                L.append("%s decl=%s -> in=%s out=%s %s" % (tid, decl.get_name() if decl else None, [(p.name, p.type_id) for p in ni.input_pins], [(p.name, p.type_id) for p in ni.output_pins], fr[:200]))
                BT_.delete_node(n)
            except Exception as e:
                L.append("%s decl=%s err %s" % (tid, decl.get_name() if decl else None, str(e)[:200]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
