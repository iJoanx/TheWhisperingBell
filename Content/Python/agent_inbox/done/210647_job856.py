import unreal, importlib
import twbt2 as T
importlib.reload(T)
from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
import editor_toolset.toolsets.blueprint as B
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump856.txt"
L = []
CODE = """(fn ApplySewerView (InSewer)
  (CallFunction|SetSewerLayer :InSewer InSewer)
  (CallFunction|SetSurfaceLayers :InSewer InSewer)
  (CallFunction|SetSkyEffects :InSewer InSewer)
  (Development|PrintString :InString (Utilities|String|Append (Utilities|String|Append "SEWER VIEW  in sewer = " (Utilities|String|ToString(Boolean) InSewer)) (Utilities|String|Append "   by " (Utilities|String|GetDisplayName self))) :Duration 10.0)
  (Utilities|FlowControl|Delay 1.0)
  (Development|PrintString :InString (Utilities|String|Append "SEWER VIEW  DL_Sky state after 1s = " (Utilities|String|ToString(Byte) (DataLayers|GetDataLayerInstanceRuntimeState (WorldPartition|GetDataLayerManager) (DataLayers|GetDataLayerInstanceFromAsset (WorldPartition|GetDataLayerManager) "/Game/Houses/DataLayers/DL_Sky.DL_Sky")))) :Duration 10.0))"""
try:
    B._BlueprintCache._graph_node_types.clear(); B._BlueprintCache._macros.clear()
    for bp in ("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry", "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Exit"):
        g = unreal.load_object(None, T.graph(bp, "ApplySewerView")["refPath"])
        for n in BT_.find_nodes(g):
            if n.get_class().get_name() not in ("K2Node_FunctionEntry", "K2Node_FunctionResult"):
                BT_.delete_node(n)
        try:
            T.call(T.BT, "write_graph_dsl", {"graph": T.graph(bp, "ApplySewerView"), "code": CODE})
        except Exception as e:
            L.append("%s full write failed (%s), writing without the delayed line" % (bp.split("/")[-1], str(e)[:300]))
            for n in BT_.find_nodes(g):
                if n.get_class().get_name() not in ("K2Node_FunctionEntry", "K2Node_FunctionResult"):
                    BT_.delete_node(n)
            T.call(T.BT, "write_graph_dsl", {"graph": T.graph(bp, "ApplySewerView"), "code": CODE.split("\n  (Utilities|FlowControl|Delay")[0] + ")"})
        T.call(T.BT, "compile_blueprint", {"blueprint": T.ref(bp + "." + bp.split("/")[-1])})
        L.append("%s %s" % (bp.split("/")[-1], unreal.load_asset(bp).get_editor_property("status")))
    L.append(T.call(T.BT, "read_graph_dsl", {"graph": T.graph("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry", "ApplySewerView")}))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(L))
