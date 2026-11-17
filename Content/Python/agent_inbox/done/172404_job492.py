import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
for P in ('/Game/ThirdPerson/Blueprints/CBP_PC_Hope', '/Game/ThirdPerson/Blueprints/CBP_PC_GolKosh', '/Game/ThirdPerson/Blueprints/CBP_PC_Fishgut'):
    if not unreal.EditorAssetLibrary.does_asset_exist(P): out.append("missing " + P); continue
    bp = unreal.load_asset(P)
    chain = []
    c = bp.generated_class()
    while c:
        chain.append(c.get_path_name()); 
        try: c = unreal.get_type_hierarchy(c)[1] if False else c.get_super_class()
        except Exception: c = None
        if len(chain) > 8: break
    out.append("%s: %s" % (P.split('/')[-1], chain))
open(D + "dump492.txt", "w").write("\n".join(out))
