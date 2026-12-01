import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump759.txt"
L = []
try:
    allj = json.loads(unreal.ToolsetRegistry.get_all_toolset_json_schemas())
    for t in allj:
        if "UMG" in t.get("name", ""):
            s = json.dumps(t)
            i = s.find("BindToEventProperty")
            L.append(s[max(0, i - 200):i + 2500])
    if len(L) == 0:
        L.append(str([t.get("name") for t in allj]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(L))
