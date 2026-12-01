import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump704.txt"
L = []
def g(o, p):
    try: return o.get_editor_property(p)
    except Exception as e: return "?"
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    # data layer assets
    L.append("== DataLayerAsset")
    for a in ar.get_assets(unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "DataLayerAsset")],
                                           package_paths=["/Game"], recursive_paths=True)):
        o = unreal.load_asset(str(a.package_name))
        L.append("  %s type=%s" % (a.package_name, g(o, "data_layer_type")))
    # data layer instances in the world
    L.append("== DataLayerInstances in world")
    sub = unreal.get_editor_subsystem(unreal.DataLayerEditorSubsystem)
    for d in sub.get_all_data_layers():
        L.append("  %s cls=%s type=%s asset=%s init_runtime=%s loaded_in_editor=%s" % (
            d.get_data_layer_short_name() if hasattr(d, "get_data_layer_short_name") else d.get_name(),
            d.get_class().get_name(),
            d.get_type() if hasattr(d, "get_type") else "?",
            (d.get_asset().get_path_name() if hasattr(d, "get_asset") and d.get_asset() else None),
            g(d, "initial_runtime_state"), g(d, "is_initially_loaded_in_editor")))
    # blueprints / widgets by name
    L.append("== interesting blueprints")
    keys = ("sewer", "time", "day", "menu", "setting", "dither", "sky", "weather", "gamemode", "gameinstance", "controller", "hud", "save")
    for a in ar.get_assets(unreal.ARFilter(package_paths=["/Game"], recursive_paths=True,
                                           class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "Blueprint"),
                                                        unreal.TopLevelAssetPath("/Script/UMGEditor", "WidgetBlueprint")])):
        n = str(a.asset_name).lower()
        if any(k in n for k in keys) and not str(a.package_name).startswith(("/Game/StarterContent", "/Game/Characters/Mannequins")):
            L.append("  %s (%s)" % (a.package_name, a.asset_class_path.asset_name))
    # project game settings
    gm = unreal.get_default_object(unreal.GameMapsSettings) if hasattr(unreal, "GameMapsSettings") else None
    if gm:
        for p in ("game_default_map", "editor_startup_map", "game_instance_class", "default_game_mode" ):
            L.append("GameMaps %s = %s" % (p, g(gm, p)))
    w = unreal.EditorLevelLibrary.get_editor_world()
    ws = w.get_world_settings()
    L.append("world %s gamemode override %s" % (w.get_path_name(), g(ws, "default_game_mode")))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
