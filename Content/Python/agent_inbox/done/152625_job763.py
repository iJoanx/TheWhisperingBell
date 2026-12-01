import unreal, json, importlib
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump763.txt"
L = []
MM = "/Game/Menus/WB_MainMenu"
try:
    bp = unreal.load_asset("/Game/Menus/WB_Options")
    L.append("WB_Options status: %s" % bp.get_editor_property("status"))
    g = T.graph(MM, "EventGraph")
    for f in ("FromMainMenu", "LoadDither", "ApplyDither", "ScaleBoxLogo", "Viewport|AddToViewport"):
        L.append("types %s: %s" % (f, T.call(T.BT, "find_node_types", {"graph": g, "type_id_filter": f, "context_pins": []})))
    w = unreal.load_object(None, MM + ".WB_MainMenu:WidgetTree.ScaleBoxLogo")
    L.append("logo %s" % w)
    if w:
        for p in ("visibility", "is_variable", "render_opacity"):
            try:
                L.append("  %s=%s" % (p, w.get_editor_property(p)))
            except Exception as e:
                L.append("  %s err %s" % (p, e))
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for n in ("BP_ThirdPersonGameMode", "BP_MainMenuGmamemode"):
        a = [str(x.package_name) for x in ar.get_assets_by_package_name_list([]) ] if False else None
    flt = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "Blueprint")], package_paths=["/Game"], recursive_paths=True)
    for x in ar.get_assets(flt):
        if "GameMode" in str(x.asset_name) or "Gmamemode" in str(x.asset_name):
            L.append("GM: %s" % x.package_name)
    # main menu live nodes + DSL
    L.append(T.call(T.BT, "read_graph_dsl", {"graph": g}))
    from editor_toolset.toolsets.blueprint import BlueprintTools as BT_
    gg = unreal.load_object(None, g["refPath"])
    for n in BT_.find_nodes(gg):
        ni = BT_._get_node_info(n)
        L.append("%s %s outs=%s" % (n.get_name(), ni.type_id, [(p.name, len(p.connected_pins)) for p in ni.output_pins]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
