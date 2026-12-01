import unreal, json, os
from collections import Counter
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump625.txt", "w", encoding="utf-8").write("\n".join(out))
def uv5(m):
    md = m.get_static_mesh_description(0)
    uv = md.get_vertex_instance_uv(unreal.VertexInstanceID(0), 5)
    h = int(round(uv.x)); s = h // 16
    return (h - 16 * s - 1, s, round(1.0 - uv.y, 4), (uv.x, uv.y))      # ward index (-1 none), set, random, raw
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    assets = [a for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'StaticMesh')) if str(a.package_path) == '/Game/Houses/Meshes']
    towers, houses = [], []
    for i, a in enumerate(assets):
        m = unreal.load_asset(str(a.package_name)); b = m.get_bounds()
        rec = (str(a.package_name), b.origin.x - b.box_extent.x, b.origin.x + b.box_extent.x, b.origin.y - b.box_extent.y, b.origin.y + b.box_extent.y, b.origin.x, b.origin.y)
        (towers if str(a.asset_name).startswith('SM_Towers') else houses).append(rec)
        if i % 400 == 399: unreal.SystemLibrary.collect_garbage()
    unreal.SystemLibrary.collect_garbage()
    log("meshes: %d towers, %d houses" % (len(towers), len(houses)))
    res = Counter(); plan = []
    for t in towers:
        cx, cy = t[5], t[6]
        cand = [h for h in houses if h[1] <= cx <= h[2] and h[3] <= cy <= h[4]]
        tw = uv5(unreal.load_asset(t[0]))
        if not cand:
            res['no house below'] += 1; plan.append((t[0], None, tw, None)); continue
        h = min(cand, key=lambda h: (h[2] - h[1]) * (h[4] - h[3]))
        hv = uv5(unreal.load_asset(h[0]))
        same = (tw[0], tw[1], tw[2]) == (hv[0], hv[1], hv[2])
        res['matches its house' if same else 'differs from its house'] += 1
        if tw[0] < 0: res['tower has no ward'] += 1
        plan.append((t[0], h[0], tw, hv))
    log("result: %s" % dict(res))
    for p in plan[:12]:
        log("  %s  tower ward/set/rand=%s  house %s=%s" % (p[0].split('/')[-1], p[2][:3], p[1].split('/')[-1] if p[1] else None, p[3][:3] if p[3] else None))
    json.dump([(p[0], p[1], p[3][3] if p[3] else None) for p in plan], open(D + "tower_plan625.json", "w"))
    log("(read only; plan saved to tower_plan625.json)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
