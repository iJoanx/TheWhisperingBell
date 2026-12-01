import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump732.txt"
L = []
BP = "/Game/__AgentTemp/BP_DslTest"
try:
    bpr = T.ref(BP + ".BP_DslTest")
    try:
        L.append("exists already" if "ZZ_Test" in str(T.call(T.BT, "list_graphs", {"blueprint": bpr})) else "add fn: %s" % T.call(T.BT, "add_function_graph", {"blueprint": bpr, "graph_name": "ZZ_Test"}))
    except Exception as e:
        L.append("add fn err: %s" % e)
    g = T.graph(BP, "ZZ_Test")
    try:
        L.append("param: %s" % T.call(T.BT, "add_function_param", {"graph": g, "param_name": "InSewer", "param_type": "bool", "input_param": True}))
    except Exception as e:
        L.append("param err: %s" % e)
    def count():
        return len([n for n in unreal.ObjectIterator(unreal.EdGraphNode) if n.get_path_name().startswith(BP + ".BP_DslTest:ZZ_Test.")])
    code1 = """(fn ZZ_Test (InSewer)
  (bind m (WorldPartition|GetDataLayerManager))
  (bind i (DataLayers|GetDataLayerInstancefromAsset :self m :InDataLayerAsset "/Game/Houses/DataLayers/DL_Walls.DL_Walls"))
  (if InSewer
    (DataLayers|SetDataLayerInstanceRuntimeState :self m :InDataLayerInstance i :InState "Loaded" :bInIsRecursive false)
    (else
      (DataLayers|SetDataLayerInstanceRuntimeState :self m :InDataLayerInstance i :InState "Activated" :bInIsRecursive false))))"""
    r = T.call(T.BT, "write_graph_dsl", {"graph": g, "code": code1})
    L.append("write1: %s  nodes=%d" % (str(r)[:500], count()))
    r = T.call(T.BT, "write_graph_dsl", {"graph": g, "code": code1})
    L.append("write2: %s  nodes=%d" % (str(r)[:500], count()))
    back = T.call(T.BT, "read_graph_dsl", {"graph": g})
    L.append("read back:\n%s" % back)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
