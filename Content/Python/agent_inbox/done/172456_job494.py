import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for a in ar.get_assets_by_path('/Game', recursive=True):
    if str(a.asset_class_path.asset_name) != 'Blueprint': continue
    pc = str(a.get_tag_value('ParentClass')); npc = str(a.get_tag_value('NativeParentClass'))
    if 'Character' in npc or 'TWB' in npc or 'CBP' in pc:
        out.append("%s | parent=%s | native=%s" % (a.package_name, pc, npc))
open(D + "dump494.txt", "w").write("\n".join(out))
