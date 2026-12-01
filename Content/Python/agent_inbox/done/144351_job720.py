import unreal, json
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump720.txt"
FULL = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\toolsets.json"
L = []
try:
    R = unreal.ToolsetRegistry
    L.append("is_available: %s" % R.is_available())
    try:
        s = R.get_all_toolset_json_schemas()
    except Exception as e:
        s = None
        L.append("get_all err %s" % e)
    if s is not None:
        txt = s if isinstance(s, str) else str(s)
        open(FULL, "w", encoding="utf-8").write(txt)
        L.append("schemas length %d" % len(txt))
    import inspect
    for fn in ("execute_tool", "get_toolset_json_schema", "get_all_toolset_json_schemas"):
        try:
            L.append("%s doc: %s" % (fn, getattr(R, fn).__doc__[:800]))
        except Exception as e:
            L.append("%s doc ? %s" % (fn, e))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
