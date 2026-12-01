import unreal, json, importlib
import twb_tools as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump723.txt"
DOC = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dsl_docs.txt"
DSL = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dsl_"
L = []
try:
    d = T.call(T.BT, "get_graph_dsl_docs", {}, raw=True)
    open(DOC, "w", encoding="utf-8").write(d if isinstance(d, str) else json.dumps(d))
    L.append("docs %d chars" % len(d))
    # schema of read_graph_dsl / get_graph args
    sch = T.schema(T.BT)
    for t in sch["tools"]:
        if t["name"].split(".")[-1] in ("read_graph_dsl", "write_graph_dsl", "get_graph", "create_node", "find_node_types", "connect_pins", "find_nodes"):
            L.append("== %s\n%s" % (t["name"], json.dumps(t, indent=1)[:2500]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
