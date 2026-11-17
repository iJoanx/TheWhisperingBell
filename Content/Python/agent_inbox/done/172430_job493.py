import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
for P in ('/Game/ThirdPerson/Blueprints/CBP_PC_Hope', '/Game/ThirdPerson/Blueprints/CBP_PC_GolKosh', '/Game/ThirdPerson/Blueprints/CBP_PC_Fishgut'):
    bp = unreal.load_asset(P); chain = []
    for _ in range(8):
        try: pc = bp.get_editor_property('parent_class')
        except Exception as e: chain.append("ERR %s" % str(e)[:80]); break
        if pc is None: break
        chain.append(pc.get_path_name())
        path = pc.get_path_name()
        if path.startswith('/Script/'): break
        bp = unreal.load_asset(path.split('.')[0])
    out.append("%s: %s" % (P.split('/')[-1], chain))
open(D + "dump493.txt", "w").write("\n".join(out))
