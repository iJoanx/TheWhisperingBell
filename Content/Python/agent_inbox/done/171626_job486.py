import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for a in ar.get_assets_by_path('/Game', recursive=True):
    n = str(a.asset_name)
    if 'eleport' in n or 'Blink' in n or 'Warp' in n:
        out.append("%s  [%s]" % (a.package_name, a.asset_class_path.asset_name))
open(D + "dump486.txt", "w", encoding="utf-8").write("\n".join(out) or "none")
