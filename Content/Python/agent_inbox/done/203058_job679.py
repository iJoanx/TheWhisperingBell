import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump679.txt"
lines = []
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    flt = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "Texture2D")],
                          package_paths=["/Game"], recursive_paths=True)
    for a in ar.get_assets(flt):
        n = str(a.asset_name)
        if "TopSpecial" not in n:
            continue
        tex = unreal.load_asset(str(a.package_name))
        aid = tex.get_editor_property("asset_import_data")
        info = ""
        try:
            for sf in aid.get_editor_property("source_data").get_editor_property("source_files"):
                info += " | %s ts=%s md5=%s" % (sf.get_editor_property("relative_filename"),
                                                sf.get_editor_property("timestamp"),
                                                sf.get_editor_property("file_hash"))
        except Exception as e:
            info = " src=%s (%s)" % (aid.get_first_filename(), e)
        lines.append("%s %dx%d%s" % (a.package_name, tex.blueprint_get_size_x(), tex.blueprint_get_size_y(), info))
except Exception:
    import traceback; lines.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(lines))
