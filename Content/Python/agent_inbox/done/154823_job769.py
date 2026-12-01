import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump769.txt"
L = []
WO = "/Game/Menus/WB_Options"
try:
    allj = json.loads(unreal.ToolsetRegistry.get_all_toolset_json_schemas())
    for t in allj:
        nm = t.get("name", "")
        if nm.startswith("UMGToolSet") or nm.endswith(("set_properties", "list_properties", "duplicate", "get_properties")) or "Widget" in nm:
            L.append("TOOL %s: %s" % (nm, json.dumps(t.get("inputSchema"))[:1500]))
            L.append("   desc: %s" % t.get("description", "")[:400])
    g = T.graph(WO, "EventGraph")
    for f in ("ExecuteConsoleCommand", "GetViewportSize", "SoundMixClassOverride", "PushSoundMix", "ToString(Float)", "Conv_FloatToString", "Float|ToString", "GetScreenResolution", "BreakIntPoint", "IntPoint"):
        L.append("types %s: %s" % (f, [t for t in T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": f, "context_pins": []}) if "Casting" not in t][:15]))
    ini = open(r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Config\DefaultEngine.ini", encoding="utf-8", errors="ignore").read()
    i = ini.find("AudioSettings")
    L.append("ini audio: %r" % (ini[i - 50:i + 600] if i >= 0 else "none"))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
