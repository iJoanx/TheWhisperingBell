import unreal
from collections import Counter
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump566.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    res = Counter(); ex = {}
    for a in ar.get_assets_by_path('/Game', recursive=True):
        if str(a.asset_class_path.asset_name) != 'StaticMesh': continue
        n = str(a.asset_name)
        kind = 'tower' if n.startswith('SM_Towers') else 'house' if n.startswith('SM_Houses') else None
        if not kind: continue
        m = unreal.load_asset(str(a.package_name))
        bs = sms.get_lod_build_settings(m, 0)
        key = (kind, bs.get_editor_property('use_full_precision_u_vs'), bs.get_editor_property('recompute_normals'), bs.get_editor_property('recompute_tangents'))
        res[key] += 1; ex.setdefault(key, n)
    for k, v in sorted(res.items()):
        log("%s full_precision_uvs=%s recompute_normals=%s recompute_tangents=%s : %d meshes (e.g. %s)" % (k[0], k[1], k[2], k[3], v, ex[k]))
    # read the Custom node code that picks roof vs wall
    mat = unreal.load_asset('/Game/Houses/M_Houses_Master')
    for n in ('MaterialExpressionCustom_0', 'MaterialExpressionCustom_1', 'MaterialExpressionCustom_4'):
        e = unreal.load_object(None, '/Game/Houses/M_Houses_Master.M_Houses_Master:' + n)
        log("\n==== %s\n%s" % (n, e.get_editor_property('code')[:3500]))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
