import unreal, json, importlib
import twbt as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump725.txt"
DSL = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dsl_%s.txt"
GRAPHS = [("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry", "ApplySewerView"),
          ("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry", "UseEntry"),
          ("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry", "EventGraph"),
          ("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Exit", "EventGraph"),
          ("/Game/Menus/WB_MainMenu", "EventGraph"),
          ("/Game/Menus/WB_Pause", "EventGraph")]
L = []
try:
    d = T.call(T.BT, "get_graph_dsl_docs", {}, raw=True)
    try:
        d = json.loads(d).get("returnValue", d)
    except Exception:
        pass
    open(DSL % "docs", "w", encoding="utf-8").write(d)
    L.append("docs ok")
    for bp, gname in GRAPHS:
        try:
            g = T.call(T.BT, "get_graph", {"blueprint": {"refPath": bp + "." + bp.split("/")[-1]}, "graph_name": gname})
            gp = g["returnValue"]["refPath"] if isinstance(g, dict) else g
            code = T.call(T.BT, "read_graph_dsl", {"graph": {"refPath": gp}})
            code = code.get("returnValue", code) if isinstance(code, dict) else code
            open(DSL % (bp.split("/")[-1] + "__" + gname), "w", encoding="utf-8").write("// " + gp + "\n" + code)
            L.append("ok %s %s (%s) %d chars" % (bp, gname, gp, len(code)))
        except Exception as e:
            L.append("FAIL %s %s: %s" % (bp, gname, e))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
