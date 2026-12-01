import unreal, json
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump770.txt"
L = []
try:
    allj = json.loads(unreal.ToolsetRegistry.get_all_toolset_json_schemas())
    for t in allj:
        nm = t.get("name", "")
        if "UMG" in nm or "ObjectTools" in nm:
            L.append("== %s keys %s" % (nm, list(t.keys())))
            for tool in t.get("tools", []) or []:
                tn = tool.get("name", "")
                L.append("TOOL %s: %s" % (tn, json.dumps(tool.get("inputSchema"))[:900]))
                L.append("   desc: %s" % tool.get("description", "")[:300].replace("\n", " "))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
