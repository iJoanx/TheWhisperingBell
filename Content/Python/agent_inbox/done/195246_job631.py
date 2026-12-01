import unreal
from collections import Counter
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump631.txt", "w", encoding="utf-8").write("\n".join(out))
def dec(u, v):
    h = int(round(u)); s = h // 16
    return (h - 16 * s - 1, s, round(1.0 - v, 4))
try:
    SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    towers = [a for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'StaticMesh')) if str(a.package_path) == '/Game/Houses/Meshes' and str(a.asset_name).startswith('SM_Towers_Towers')]
    res = Counter(); ex = []
    for a in towers:
        m = unreal.load_asset(str(a.package_name))
        before = m.get_static_mesh_description(0).get_vertex_instance_uv(unreal.VertexInstanceID(0), 5)
        m.modify()
        for i in range(SMS.get_lod_count(m)):
            bs = SMS.get_lod_build_settings(m, i)
            bs.set_editor_property('use_full_precision_u_vs', True)
            SMS.set_lod_build_settings(m, i, bs)          # full rebuild from the source model, with these build settings
        after = m.get_static_mesh_description(0).get_vertex_instance_uv(unreal.VertexInstanceID(0), 5)
        kept = abs(before.x - after.x) < 1e-3 and abs(before.y - after.y) < 1e-3
        res['uv5 kept' if kept else 'uv5 CHANGED'] += 1
        res['has ward' if dec(after.x, after.y)[0] >= 0 else 'no ward'] += 1
        if not kept and len(ex) < 5: ex.append((str(a.asset_name), dec(before.x, before.y), dec(after.x, after.y)))
    log("towers rebuilt: %d  %s" % (len(towers), dict(res)))
    for x in ex: log("  changed: %s" % (x,))
    log("(not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
