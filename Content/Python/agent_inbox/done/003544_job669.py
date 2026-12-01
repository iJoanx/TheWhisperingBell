import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
try:
    lib = unreal.MaterialEditingLibrary
    mat = unreal.load_asset("/Game/Houses/M_Houses_Master")
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    # which material do the house meshes use?
    flt = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "StaticMesh")], package_paths=["/Game"], recursive_paths=True)
    cnt = {}
    n = 0
    for a in ar.get_assets(flt):
        nm = str(a.asset_name)
        if not nm.startswith("SM_Houses_Block"):
            continue
        n += 1
        if n > 40:
            break
        sm = a.get_asset()
        for sl in sm.get_editor_property("static_materials"):
            mi = sl.get_editor_property("material_interface")
            k = mi.get_path_name() if mi else "None"
            cnt[k] = cnt.get(k, 0) + 1
    out.append("materials on first 40 SM_Houses_Block meshes: %s" % cnt)
    aes = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
    try:
        opened = [x.get_path_name() for x in aes.get_all_edited_assets()]
    except Exception as e:
        opened = ["?" + str(e)]
    out.append("open editors: %s" % opened)
    params = []
    for e in unreal.ObjectIterator(unreal.MaterialExpressionScalarParameter):
        try:
            if e.get_outer() is not None and e.get_outer().get_path_name() == mat.get_path_name():
                params.append(e)
        except Exception:
            pass
    out.append("scalar params in master: %d" % len(params))
    if any("M_Houses_Master" in p for p in opened if isinstance(p, str)):
        out.append("ABORT: material editor open")
    else:
        ch = []
        for e in params:
            nm = str(e.get_editor_property("parameter_name"))
            if nm in ("WindowPairing", "HideWindows"):
                old = e.get_editor_property("default_value")
                e.set_editor_property("default_value", 1.0)
                ch.append("%s %s -> 1" % (nm, old))
        out.append("changed: %s" % ch)
        if ch:
            lib.recompile_material(mat)
            for nm in ("WindowPairing", "HideWindows"):
                out.append("now %s = %s" % (nm, lib.get_material_default_scalar_parameter_value(mat, nm)))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump669.txt", "w").write("\n".join(out) + "\ndone\n")
