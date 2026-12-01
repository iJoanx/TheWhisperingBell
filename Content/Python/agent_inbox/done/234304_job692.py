import unreal, os, shutil
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump692.txt"
SRC = r"C:\Users\Admin\Documents\Blender\Whispering Bell\New house method\Atlas\North\Atlas_North_01"
DISK = r"C:\Users\Admin\Documents\Blender\Whispering Bell\New house method\Waterdeep\textures"
SLOTS = ["BottomFloorEmpty", "Special2", "TopFloorNarrowEmpty"]
WARDS = ["Sea", "North", "Castle", "Trades", "South", "Dock", "CODD", "Field"]
SKIP = {"Atlas_North_02"}
L = []
try:
    files = {s: os.path.join(SRC, "T_Mask_%s.png" % s) for s in SLOTS}
    for s, f in files.items():
        L.append("%s exists=%s" % (f, os.path.isfile(f)))
    if not all(os.path.isfile(f) for f in files.values()):
        raise RuntimeError("source file missing")
    tasks, keep = [], {}
    folders = []
    for w in WARDS:
        for i in range(1, 5):
            fn = "Atlas_%s_%02d" % (w, i)
            if fn in SKIP:
                continue
            folders.append(fn)
            for s in SLOTS:
                pkg = "/Game/Houses/Source/%s/T_Mask_%s" % (fn, s)
                if unreal.EditorAssetLibrary.does_asset_exist(pkg):
                    t = unreal.load_asset(pkg)
                    keep[pkg] = {p: t.get_editor_property(p) for p in
                                 ["srgb", "compression_settings", "filter", "mip_gen_settings", "lod_group", "address_x", "address_y"]}
                else:
                    L.append("note: %s did not exist, creating" % pkg)
                tk = unreal.AssetImportTask()
                tk.filename = files[s]
                tk.destination_path = "/Game/Houses/Source/" + fn
                tk.destination_name = "T_Mask_" + s
                tk.replace_existing = True
                tk.replace_existing_settings = False
                tk.automated = True
                tk.save = False
                tasks.append(tk)
            # keep the disk copies in step (so a later full re-import gives the same masks)
            d = os.path.join(DISK, fn)
            if os.path.isdir(d):
                for s in SLOTS:
                    for name in ("T_Mask_%s.png" % s, "Mask_%s.png" % s):
                        p = os.path.join(d, name)
                        if os.path.isfile(p) or name.startswith("T_"):
                            shutil.copyfile(files[s], p)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    ok = 0
    for fn in folders:
        for s in SLOTS:
            pkg = "/Game/Houses/Source/%s/T_Mask_%s" % (fn, s)
            t = unreal.load_asset(pkg)
            st = keep.get(pkg, {"srgb": False})
            for p, v in st.items():
                try:
                    if t.get_editor_property(p) != v:
                        t.set_editor_property(p, v)
                except Exception:
                    pass
            if t.get_editor_property("srgb"):
                t.set_editor_property("srgb", False)
            src = t.get_editor_property("asset_import_data").get_first_filename()
            if "Atlas/North/Atlas_North_01" in src.replace("\\", "/"):
                ok += 1
            else:
                L.append("NOT replaced? %s src=%s" % (pkg, src))
    L.append("folders %d (skipped %s), textures replaced %d / %d" % (len(folders), sorted(SKIP), ok, len(folders) * len(SLOTS)))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
