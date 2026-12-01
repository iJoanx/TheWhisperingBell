import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump729.txt"
L = []
BP = "/Game/__AgentTemp/BP_DslTest"
try:
    bpr = T.ref(BP + ".BP_DslTest")
    try:
        r = T.call(T.BT, "add_function_graph", {"blueprint": bpr, "graph_name": "ZZ_Test"})
        L.append("add fn: %s" % r)
    except Exception as e:
        L.append("add fn err: %s" % e)
    g = T.graph(BP, "ZZ_Test")
    def count():
        return len([n for n in unreal.ObjectIterator(unreal.EdGraphNode) if n.get_path_name().startswith(BP + ".BP_DslTest:ZZ_Test.")])
    code1 = """(fn ZZ_Test (InSewer)
  (bind m (WorldPartition|GetDataLayerManager self))
  (bind i (DataLayers|GetDataLayerInstancefromAsset :self m :InDataLayerAsset "/Game/Houses/DataLayers/DL_Walls.DL_Walls"))
  (DataLayers|SetDataLayerInstanceRuntimeState :self m :InDataLayerInstance i :InState (select InSewer "Loaded" "Activated")))"""
    r = T.call(T.BT, "write_graph_dsl", {"graph": g, "code": code1})
    L.append("write1: %s  nodes=%d" % (str(r)[:500], count()))
    r = T.call(T.BT, "write_graph_dsl", {"graph": g, "code": code1})
    L.append("write2: %s  nodes=%d" % (str(r)[:500], count()))
    back = T.call(T.BT, "read_graph_dsl", {"graph": g})
    L.append("read back:\n%s" % back)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
