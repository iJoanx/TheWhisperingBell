import unreal, os
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump681.txt"
SRC = r"C:\Users\Admin\Documents\Blender\Whispering Bell\New house method\Waterdeep\textures\T_WardPalette.png"
lines = []
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    hits = [a for a in ar.get_assets(unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "Texture2D")],
                                                     package_paths=["/Game"], recursive_paths=True))
            if str(a.asset_name) == "T_WardPalette"]
    lines.append("found %s" % [str(h.package_name) for h in hits])
    props = ["srgb", "compression_settings", "filter", "mip_gen_settings", "lod_group",
             "address_x", "address_y", "never_stream"]
    for h in hits:
        pkg = str(h.package_name)
        tex = unreal.load_asset(pkg)
        keep = {}
        for p in props:
            try: keep[p] = tex.get_editor_property(p)
            except Exception: pass
        lines.append("before %s %dx%d %s" % (pkg, tex.blueprint_get_size_x(), tex.blueprint_get_size_y(), keep))
        t = unreal.AssetImportTask()
        t.filename = SRC
        t.destination_path = str(h.package_path)
        t.destination_name = "T_WardPalette"
        t.replace_existing = True
        t.replace_existing_settings = False
        t.automated = True
        t.save = False
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
        tex = unreal.load_asset(pkg)
        for p, v in keep.items():
            try:
                if tex.get_editor_property(p) != v:
                    tex.set_editor_property(p, v)
            except Exception as e:
                lines.append("  restore %s: %s" % (p, e))
        lines.append("after  %s %dx%d src=%s" % (pkg, tex.blueprint_get_size_x(), tex.blueprint_get_size_y(),
                                                 tex.get_editor_property("asset_import_data").get_first_filename()))
except Exception:
    import traceback; lines.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(lines))
