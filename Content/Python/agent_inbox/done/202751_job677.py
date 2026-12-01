import unreal, os
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump677.txt"
SRC = r"C:\Users\Admin\Documents\Blender\Whispering Bell\New house method\Waterdeep\textures\Atlas_North_01"
lines = []
def log(s):
    lines.append(str(s))
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    flt = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "Texture2D")],
                          package_paths=["/Game"], recursive_paths=True)
    found = []
    for a in ar.get_assets(flt):
        n = str(a.asset_name)
        if n in ("T_Mask_TopSpecial1", "T_Mask_TopSpecial2"):
            found.append((n, str(a.package_path), str(a.package_name)))
    log("found %d" % len(found))
    props = ["srgb", "compression_settings", "filter", "mip_gen_settings", "lod_group",
             "address_x", "address_y", "never_stream", "compression_no_alpha"]
    tasks = []
    keep = {}
    for n, folder, pkg in found:
        tex = unreal.load_asset(pkg)
        st = {}
        for p in props:
            try: st[p] = tex.get_editor_property(p)
            except Exception: pass
        keep[pkg] = st
        t = unreal.AssetImportTask()
        t.filename = os.path.join(SRC, n + ".png")
        t.destination_path = folder
        t.destination_name = n
        t.replace_existing = True
        t.replace_existing_settings = False
        t.automated = True
        t.save = False
        tasks.append(t)
        log("%s  size %dx%d  settings %s" % (pkg, tex.blueprint_get_size_x(), tex.blueprint_get_size_y(), st))
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    for pkg, st in keep.items():
        tex = unreal.load_asset(pkg)
        for p, v in st.items():
            try: tex.set_editor_property(p, v)
            except Exception as e: log("  restore %s fail %s" % (p, e))
        tex.post_edit_change()
        try:
            src = tex.get_editor_property("asset_import_data").get_first_filename()
        except Exception:
            src = "?"
        log("replaced %s  now %dx%d  src %s" % (pkg, tex.blueprint_get_size_x(), tex.blueprint_get_size_y(), src))
    log("done")
except Exception as e:
    import traceback
    log("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(lines))
