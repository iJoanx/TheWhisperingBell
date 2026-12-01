import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump787.txt"
L = []
try:
    g = T.graph("/Game/Menus/WB_MainMenu", "EventGraph")
    for f in ("SetRenderOpacity", "SetRenderTranslation", "MakeVector2D", "FInterpToConstant", "GetCachedGeometry", "GetAbsolutePosition",
              "AbsolutetoLocal", "StreamingCompleted", "SetPercent", "GetRealTimeSeconds", "GetTimeSeconds", "Float|Sin", "Exp", "GetDesiredSize", "GetLocalSize"):
        L.append("types %s: %s" % (f, [t for t in T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": f, "context_pins": []}) if "Casting" not in t][:12]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
