import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump678.txt"
lines = []
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    flt = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "Texture2D")],
                          package_paths=["/Game/Houses/Source"], recursive_paths=True)
    fixed = 0; ok = 0
    for a in ar.get_assets(flt):
        n = str(a.asset_name)
        if n not in ("T_Mask_TopSpecial1", "T_Mask_TopSpecial2"):
            continue
        tex = unreal.load_asset(str(a.package_name))
        want = {"srgb": False,
                "compression_settings": unreal.TextureCompressionSettings.TC_DEFAULT,
                "filter": unreal.TextureFilter.TF_DEFAULT,
                "mip_gen_settings": unreal.TextureMipGenSettings.TMGS_FROM_TEXTURE_GROUP,
                "lod_group": unreal.TextureGroup.TEXTUREGROUP_WORLD}
        changed = False
        for p, v in want.items():
            if tex.get_editor_property(p) != v:
                tex.set_editor_property(p, v); changed = True
        if changed: fixed += 1
        src = tex.get_editor_property("asset_import_data").get_first_filename()
        good = src.replace("\\", "/").lower().endswith("atlas_north_01/" + n.lower() + ".png") and "waterdeep" in src.lower()
        ok += good
        lines.append("%s  %dx%d  dirty=%s  src=%s%s" % (a.package_name, tex.blueprint_get_size_x(), tex.blueprint_get_size_y(),
                     unreal.EditorAssetLibrary.is_asset_dirty(str(a.package_name)) if hasattr(unreal.EditorAssetLibrary,'is_asset_dirty') else '?',
                     src, "" if good else "  <-- NOT REPLACED"))
    lines.insert(0, "ok %d  settings re-fixed %d" % (ok, fixed))
except Exception:
    import traceback; lines.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(lines))
