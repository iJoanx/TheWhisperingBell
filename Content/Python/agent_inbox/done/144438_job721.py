import unreal, json, time
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump721.txt"
DOC = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dsl_docs.txt"
L = []
BT = "editor_toolset.toolsets.blueprint.BlueprintTools"


def call(toolset, tool, args):
    r = unreal.ToolsetRegistry.execute_tool(toolset, toolset + "." + tool if not tool.startswith(toolset) else tool, json.dumps(args))
    return r


try:
    r = call(BT, "get_graph_dsl_docs", {})
    L.append("result type %s dir %s" % (type(r), [x for x in dir(r) if not x.startswith("_")]))
    for attr in ("value", "error", "is_ready", "get_value", "get_error"):
        try:
            v = getattr(r, attr)
            v = v() if callable(v) else v
            L.append("%s = %s" % (attr, str(v)[:300]))
        except Exception as e:
            L.append("%s ? %s" % (attr, e))
    try:
        L.append("props: %s" % r.to_dict() if hasattr(r, "to_dict") else "")
    except Exception as e:
        L.append("to_dict ? %s" % e)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
