import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
for n in ("SM_Houses_00", "SM_Houses_Irregular_00", "Dock_00", "Dock_00_Supports", "DockPost", "SM_Towers_Towers_00"):
    p = "/Game/Houses/Meshes/" + n
    sm = unreal.load_asset(p) if unreal.EditorAssetLibrary.does_asset_exist(p) else None
    if sm is None:
        out.append("%s: not found" % n); continue
    b = sm.get_bounding_box()
    out.append("%s: min %s max %s" % (n, b.min, b.max))
open(D + "dump676.txt", "w").write("\n".join(out) + "\ndone\n")
