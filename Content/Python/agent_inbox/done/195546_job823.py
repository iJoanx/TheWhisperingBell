import unreal, json, importlib, re
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump823.txt"
L = []
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    # who references MPC_Weather (materials / functions / BPs)
    refs = ar.get_referencers("/Game/Weather/MPC_Weather", unreal.AssetRegistryDependencyOptions(True, True, True, True, True))
    L.append("MPC_Weather referencers: %s" % [str(r) for r in refs])
    mel = unreal.MaterialEditingLibrary
    for r in refs:
        a = unreal.load_asset(str(r))
        if isinstance(a, (unreal.Material, unreal.MaterialFunction)):
            exprs = []
            try:
                if isinstance(a, unreal.Material):
                    n = mel.get_num_material_expressions(a)
                else:
                    n = -1
            except Exception:
                n = -1
            L.append("== %s (%s) exprs=%s" % (r, a.get_class().get_name(), n))
            for e in (unreal.MaterialEditingLibrary.get_material_function_expressions(a) if isinstance(a, unreal.MaterialFunction) else []) if hasattr(unreal.MaterialEditingLibrary, "get_material_function_expressions") else []:
                pass
    # houses / walls / landscape / streets materials and what functions they call
    for p in ("/Game/Houses/Materials/M_Houses_Master", "/Game/Walls/M_Walls"):
        if unreal.EditorAssetLibrary.does_asset_exist(p):
            deps = ar.get_dependencies(p, unreal.AssetRegistryDependencyOptions(True, True, True, True, True))
            L.append("%s deps: %s" % (p, [str(d) for d in deps]))
    lands = [a for a in unreal.EditorLevelLibrary.get_all_level_actors() if isinstance(a, unreal.LandscapeProxy)]
    L.append("landscape materials: %s" % sorted({a.get_editor_property("landscape_material").get_path_name() for a in lands if a.get_editor_property("landscape_material")}))
    # weather enum + SetWeather signature
    g = T.graph("/Game/Weather/BP_WeatherManager", "SetWeather")
    L.append("SetWeather:\n" + T.call(T.BT, "read_graph_dsl", {"graph": g})[:1500])
    # input mapping contexts
    imcs = ar.get_assets(unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/EnhancedInput", "InputMappingContext")], package_paths=["/Game"], recursive_paths=True))
    for x in imcs:
        imc = unreal.load_asset(str(x.package_name))
        maps = []
        for m in imc.get_editor_property("mappings"):
            act = m.get_editor_property("action")
            maps.append("%s=%s" % (act.get_name() if act else None, m.get_editor_property("key").get_editor_property("key_name")))
        L.append("IMC %s: %s" % (x.package_name, maps))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L)[:60000])
