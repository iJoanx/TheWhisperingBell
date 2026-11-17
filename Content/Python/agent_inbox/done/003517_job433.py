import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump433.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    gc = unreal.load_object(None, '/Game/ThirdPerson/Blueprints/CBP_PC_Hope.CBP_PC_Hope_C')
    cdo = unreal.get_default_object(gc)
    m = cdo.get_editor_property('mesh')
    log("mesh asset %s" % (m.get_editor_property('skeletal_mesh_asset').get_path_name() if m.get_editor_property('skeletal_mesh_asset') else None))
    log("anim mode %s" % m.get_editor_property('animation_mode'))
    ac = m.get_editor_property('anim_class')
    log("anim class %s" % (ac.get_path_name() if ac else None))
    for p in ('/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed1', '/Game/Characters/Hope/Blueprints/ABP_PC_Hope'):
        a = unreal.load_asset(p)
        if not a: log("missing " + p); continue
        log("== %s status=%s skel=%s" % (p, a.get_editor_property('status'), a.get_editor_property('target_skeleton').get_path_name() if a.get_editor_property('target_skeleton') else None))
        try: log(dumpnodes(p + '.' + p.split('/')[-1] + ':AnimGraph')[:1800])
        except Exception as e: log("dump err " + str(e)[:200])
    # recent log errors about ABP
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
