import unreal
import twbt2 as T
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump822.txt"
L = []
for bp in ("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry", "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Exit"):
    try:
        L.append("== %s\n%s" % (bp, T.call(T.BT, "read_graph_dsl", {"graph": T.graph(bp, "ApplySewerView")})[:700]))
    except Exception as e:
        L.append("err %s" % e)
open(OUT, "w", encoding="utf-8").write("\n".join(L))
