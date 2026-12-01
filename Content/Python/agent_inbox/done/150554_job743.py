import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump743.txt"
L = []
SG = "/Game/Menus/SG_TWBSettings"
BFL = "/Game/Menus/BFL_TWBSettings"
DEFAULT_DITHER = 2   # 0 Full (none), 1 Nds, 2 Psx


def bpref(p):
    return T.ref(p + "." + p.split("/")[-1])


def ensure_bp(path, parent):
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        return "exists"
    return T.call(T.BT, "create", {"folder_path": "/".join(path.split("/")[:-1]), "asset_name": path.split("/")[-1],
                                   "asset_type": T.ref(parent)})


try:
    L.append("SG: %s" % ensure_bp(SG, "/Script/Engine.SaveGame"))
    if "DitherIndex" not in str(T.call(T.BT, "list_variables", {"blueprint": bpref(SG)})):
        T.call(T.BT, "add_variable", {"blueprint": bpref(SG), "name": "DitherIndex", "type_name": "int"})
    T.call(T.BT, "compile_blueprint", {"blueprint": bpref(SG)})
    cdo = unreal.get_default_object(unreal.load_object(None, SG + ".SG_TWBSettings_C"))
    cdo.set_editor_property("DitherIndex", DEFAULT_DITHER)
    L.append("SG DitherIndex default = %s" % cdo.get_editor_property("DitherIndex"))

    L.append("BFL: %s" % ensure_bp(BFL, "/Script/Engine.BlueprintFunctionLibrary"))
    existing = str(T.call(T.BT, "list_graphs", {"blueprint": bpref(BFL)}))
    for fn, params in (("LoadDitherIndex", [("Index", "int", False)]),
                       ("SaveDitherIndex", [("Index", "int", True)]),
                       ("ApplyDither", [("Index", "int", True)])):
        if fn not in existing:
            T.call(T.BT, "add_function_graph", {"blueprint": bpref(BFL), "graph_name": fn})
            for pn, pt, inp in params:
                T.call(T.BT, "add_function_param", {"graph": T.graph(BFL, fn), "param_name": pn, "param_type": pt, "input_param": inp})
    gr = T.graph(BFL, "LoadDitherIndex")
    for flt in ("SaveGame|", "CastToSG_TWBSettings", "SG_TWBSettings|"):
        L.append("types %s: %s" % (flt, T.call(T.BT, "find_node_types", {"graph": gr, "type_id_filter": flt, "context_pins": []})[:20]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
