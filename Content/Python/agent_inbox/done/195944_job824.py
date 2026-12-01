import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump824.txt"
L = []
def exprs_of(asset):
    out = []
    for o in unreal.ObjectIterator(unreal.MaterialExpression):
        try:
            if o.get_outer() == asset or (o.get_outer() and o.get_outer().get_outer() == asset):
                out.append(o)
        except Exception:
            pass
    return out
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    mf = unreal.load_asset("/Game/Weather/MF_WeatherSurface")
    L.append("MF desc: %s" % mf.get_editor_property("description"))
    refs = ar.get_referencers("/Game/Weather/MF_WeatherSurface", unreal.AssetRegistryDependencyOptions(True, True, True, True, True))
    L.append("MF users: %s" % [str(r) for r in refs])
    for e in exprs_of(mf):
        info = e.get_class().get_name()
        for p in ("input_name", "output_name", "parameter_name", "collection", "r", "const", "text", "desc"):
            try:
                v = e.get_editor_property(p)
                info += " %s=%s" % (p, v.get_name() if hasattr(v, "get_name") else v)
            except Exception:
                pass
        L.append("  %s @(%s,%s) %s" % (e.get_name(), e.get_editor_property("material_expression_editor_x"), e.get_editor_property("material_expression_editor_y"), info))
    for p in ("/Game/Houses/M_Houses_Master", "/Game/Level/Streets/Materials/M_MasterMaskRead", "/Game/Level/waterdeep_map_Mat1", "/Game/Level/WhisperingBell/Materials/Main/M_Master_VertexLayers", "/Game/Level/WhisperingBell/Meshes/Main/Test/M_WB_Master"):
        deps = ar.get_dependencies(p, unreal.AssetRegistryDependencyOptions(True, True, True, True, True))
        m = unreal.load_asset(p)
        users = []
        L.append("%s uses MF_WeatherSurface=%s" % (p, "/Game/Weather/MF_WeatherSurface" in [str(d) for d in deps]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L)[:60000])
