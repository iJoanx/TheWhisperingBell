import unreal
import twbt2 as T
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump827.txt"
L = []
try:
    for n in ("MaterialExpressionCustom_0", "MaterialExpressionCustom_1"):
        e = unreal.load_object(None, "/Game/Weather/MF_WeatherSurface.MF_WeatherSurface:" + n)
        L.append("== %s inputs=%s\n%s" % (n, [i.get_editor_property("input_name") for i in e.get_editor_property("inputs")], e.get_editor_property("code")))
    for g in ("UpdateMaterialParams", "UpdateAmounts"):
        L.append("== %s\n%s" % (g, T.call(T.BT, "read_graph_dsl", {"graph": T.graph("/Game/Weather/BP_WeatherManager", g)})[:2500]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
