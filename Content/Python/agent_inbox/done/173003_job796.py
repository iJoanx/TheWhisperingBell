import unreal, json, importlib, inspect
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump796.txt"
L = []
LD = "/Game/Menus/WB_Loading"
try:
    import editor_toolset.toolsets.blueprint as B
    C = B._BlueprintCache
    L.append("cache members: %s" % [m for m in dir(C) if not m.startswith("__")])
    for m in dir(C):
        if any(k in m.lower() for k in ("clear", "invalid", "reset", "flush")):
            try:
                getattr(C, m)()
                L.append("called %s" % m)
            except Exception as e:
                L.append("%s: %s" % (m, e))
    for attr in [m for m in dir(C) if not m.startswith("__")]:
        v = getattr(C, attr)
        if isinstance(v, dict):
            v.clear(); L.append("cleared dict %s" % attr)
    bp = unreal.load_asset(LD)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    g = T.graph(LD, "EventGraph")
    L.append("types: %s" % T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": "Elapsed", "context_pins": []})[:20])
    L.append("types2: %s" % T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": "WB_Loading", "context_pins": []}))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
