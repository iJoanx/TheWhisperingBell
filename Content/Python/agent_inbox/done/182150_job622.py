import unreal
from collections import Counter
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump622.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    mats = [a for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'StaticMesh')) if str(a.package_path).startswith('/Game/Houses')]
    log("house-folder static meshes: %d" % len(mats))
    byfolder = Counter(str(a.package_path) for a in mats)
    log("folders: %s" % byfolder.most_common(15))
    uvc = Counter(); fp = Counter(); samples = {}
    for a in mats[:: max(1, len(mats) // 300)]:
        m = unreal.load_asset(str(a.package_name))
        n = sms.get_num_uv_channels(m, 0)
        f = sms.get_lod_build_settings(m, 0).get_editor_property('use_full_precision_u_vs')
        key = (str(a.package_path), n, f)
        uvc[key] += 1; samples.setdefault(key, str(a.asset_name))
    for k, v in uvc.most_common(): log("  %s : %d sampled (e.g. %s)" % (k, v, samples[k]))
    for p in ('/Game/Houses/HouseArray', '/Game/Houses/MaskArray'):
        try:
            t = unreal.load_asset(p); st = t.get_editor_property('source_textures')
            log("%s: %d slices, first %s" % (p, len(st), st[0].get_name() if st else None))
        except Exception as e: log("%s err %s" % (p, str(e)[:120]))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
