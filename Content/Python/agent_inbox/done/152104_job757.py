import inspect, re
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump757.txt"
L = []
try:
    import editor_toolset.toolsets.blueprint as B
    src = inspect.getsource(B)
    i = src.find("def write_graph_dsl")
    L.append(src[i:i + 3500])
    for m in re.finditer(r"def create_node\b", src):
        L.append("---- create_node @%d\n%s" % (m.start(), src[m.start():m.start() + 2500]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(L))
