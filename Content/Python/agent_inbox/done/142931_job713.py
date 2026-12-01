import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump713.txt"
L = []
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    skip = ("/Game/StarterContent", "/Game/Characters/Mannequins", "/Game/LevelPrototyping", "/Game/__ExternalActors__", "/Game/__ExternalObjects__")
    def lst(cls_pkg, cls_name, title):
        L.append("== " + title)
        for a in ar.get_assets(unreal.ARFilter(package_paths=["/Game"], recursive_paths=True,
                                               class_paths=[unreal.TopLevelAssetPath(cls_pkg, cls_name)])):
            p = str(a.package_name)
            if not p.startswith(skip):
                L.append("  " + p)
    lst("/Script/UMGEditor", "WidgetBlueprint", "Widgets")
    lst("/Script/EnhancedInput", "InputAction", "Input actions")
    lst("/Script/EnhancedInput", "InputMappingContext", "Mapping contexts")
    lst("/Script/Engine", "World", "Maps")
    # blueprints whose name hints at character / game instance / save / settings
    L.append("== Blueprints")
    for a in ar.get_assets(unreal.ARFilter(package_paths=["/Game"], recursive_paths=True,
                                           class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "Blueprint")])):
        p = str(a.package_name)
        if not p.startswith(skip):
            L.append("  " + p)
    # which IMC maps T
    for a in ar.get_assets(unreal.ARFilter(package_paths=["/Game"], recursive_paths=True,
                                           class_paths=[unreal.TopLevelAssetPath("/Script/EnhancedInput", "InputMappingContext")])):
        imc = unreal.load_asset(str(a.package_name))
        try:
            for m in imc.get_editor_property("default_key_mappings").get_editor_property("mappings"):
                k = str(m.get_editor_property("key").get_editor_property("key_name"))
                if k in ("T", "Tab", "Escape", "P", "M"):
                    L.append("IMC %s: %s -> %s" % (a.asset_name, k, m.get_editor_property("action").get_name() if m.get_editor_property("action") else None))
        except Exception:
            try:
                for m in imc.get_editor_property("mappings"):
                    k = str(m.get_editor_property("key").get_editor_property("key_name"))
                    if k in ("T", "Tab", "Escape", "P", "M"):
                        L.append("IMC %s: %s -> %s" % (a.asset_name, k, m.get_editor_property("action").get_name() if m.get_editor_property("action") else None))
            except Exception as e:
                L.append("IMC %s ? %s" % (a.asset_name, e))
    gi = unreal.get_default_object(unreal.GameMapsSettings)
    for p in ("game_instance_class", "game_default_map", "editor_startup_map"):
        try:
            v = gi.get_editor_property(p)
            L.append("GameMaps %s = %s" % (p, v.export_text() if hasattr(v, "export_text") else v))
        except Exception as e:
            L.append("GameMaps %s ? %s" % (p, e))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
