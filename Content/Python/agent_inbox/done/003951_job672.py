import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    flt = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "StaticMesh")], package_paths=["/Game"], recursive_paths=True)
    full = half = 0
    ex = []
    names = []
    for a in ar.get_assets(flt):
        nm = str(a.asset_name)
        if not (nm.startswith("SM_Houses_Block") or nm.startswith("SM_Tower")):
            continue
        names.append((nm, str(a.package_path)))
    for nm, pp in names[::max(1, len(names) // 60)]:
        sm = unreal.load_asset(pp + "/" + nm)
        try:
            bs = sm.get_editor_property("source_models")[0].get_editor_property("build_settings")
            f = bs.get_editor_property("use_full_precision_u_vs")
        except Exception as e2:
            f = "?" + str(e2)[:80]
        if f is True: full += 1
        else:
            half += 1
            if len(ex) < 8: ex.append("%s %s" % (nm, f))
    out.append("house/tower meshes: %d, sampled full=%d not=%d" % (len(names), full, half))
    out += ex
    b = [n for n in names if n[0] == "SM_Houses_Block1087"]
    out.append("Block1087: %s" % b)
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump672.txt", "w").write("\n".join(out) + "\ndone\n")
