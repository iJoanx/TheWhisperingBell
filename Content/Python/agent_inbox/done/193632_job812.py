import unreal, json, importlib, re
import twbt2 as T
importlib.reload(T)
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump812.txt"
L = []
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    def assets(cls, mod="/Script/Engine"):
        return ar.get_assets(unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath(mod, cls)], package_paths=["/Game"], recursive_paths=True))
    bps = [str(x.package_name) for x in assets("Blueprint")]
    L.append("weather/fly BPs: %s" % [p for p in bps if re.search(r"(?i)weather|rain|snow|fly|debug|cheat|control|input|hud", p)])
    L.append("widgets: %s" % [str(x.package_name) for x in assets("WidgetBlueprint", "/Script/UMGEditor")])
    L.append("MPCs: %s" % [str(x.package_name) for x in assets("MaterialParameterCollection")])
    for x in assets("MaterialParameterCollection"):
        m = unreal.load_asset(str(x.package_name))
        try:
            L.append("  %s scalars=%s" % (x.asset_name, [str(p.get_editor_property("parameter_name")) for p in m.get_editor_property("scalar_parameters")]))
        except Exception as e:
            L.append("  mpc err %s" % e)
    L.append("input actions: %s" % [str(x.asset_name) for x in assets("InputAction", "/Script/EnhancedInput")])
    # where is fly / teleport in the player blueprints
    for p in ("/Game/ThirdPerson/Blueprints/BP_Master_PC", "/Game/ThirdPerson/Blueprints/CBP_PC_Hope", "/Game/ThirdPerson/Blueprints/BP_PlayerController", "/Game/Weather/BP_WeatherManager"):
        if not unreal.EditorAssetLibrary.does_asset_exist(p):
            hits = [b for b in bps if b.endswith(p.split("/")[-1])]
            if not hits:
                continue
            p = hits[0]
        r = T.ref(p + "." + p.split("/")[-1])
        gl = [g["refPath"].split(":")[-1] for g in T.call(T.BT, "list_graphs", {"blueprint": r})]
        vs = T.call(T.BT, "list_variables", {"blueprint": r})
        L.append("== %s graphs=%s" % (p, gl))
        L.append("   vars=%s" % str(vs)[:1500])
        for gn in gl:
            try:
                d = T.call(T.BT, "read_graph_dsl", {"graph": T.graph(p, gn)})
            except Exception:
                continue
            for m in re.finditer(r"\(event [^\n]*", d):
                if re.search(r"(?i)fly|teleport|weather|debug|IA_", m.group(0)):
                    L.append("   %s: %s" % (gn, m.group(0)[:150]))
            if re.search(r"(?i)fly|noclip|SetActorEnableCollision|MOVE_Flying", d):
                i = re.search(r"(?i)fly|noclip|SetActorEnableCollision|MOVE_Flying", d).start()
                L.append("   [%s] ...%s..." % (gn, d[max(0, i - 600):i + 900]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L)[:80000])
