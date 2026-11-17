import unreal, os
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump513.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    redir = [x for x in ar.get_assets_by_path('/Game/Characters/Rat', recursive=True) if str(x.asset_name) == 'Rat_Test2_Skeleton']
    for r in redir: log("redirector at %s" % r.package_name)
    seen = set()
    for pk in [str(r.package_name) for r in redir] + ['/Game/Characters/Rat/Meshes/Rat_Skeleton']:
        for ref in ar.get_referencers(pk, unreal.AssetRegistryDependencyOptions()):
            for x in ar.get_assets_by_package_name(ref):
                if str(x.package_name) in seen: continue
                seen.add(str(x.package_name)); log("  uses skeleton: %s [%s]" % (x.package_name, x.asset_class_path.asset_name))
    # raw text search of rat-related uassets for the bone name "face"
    root = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())
    hits = []
    for dp, dn, fn in os.walk(root):
        for f in fn:
            if not f.endswith('.uasset'): continue
            p = os.path.join(dp, f)
            if 'Rat' not in p and 'Aalayah' not in p and 'Cookie' not in p and 'Milka' not in p: continue
            try: data = open(p, 'rb').read()
            except Exception: continue
            if b'face\x00' in data or b'face_02' in data:
                hits.append(p.replace(root, ''))
    log("assets containing the bone name 'face': %s" % hits)
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
