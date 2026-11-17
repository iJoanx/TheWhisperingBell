import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump440.txt", "w", encoding="utf-8").write("\n".join(out))
P = '/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed1.ABP_Unarmed1'
try:
    log("BS_Hope_Swim exists: %s" % unreal.EditorAssetLibrary.does_asset_exist('/Game/Characters/Hope/Animations/BS_Hope_Swim'))
    cdo = unreal.get_default_object(unreal.load_object(None, P + '_C'))
    for v in ('IsSwimming', 'SwimSpeedTier', 'IKAlpha'):
        try: log("var %s = %s" % (v, cdo.get_editor_property(v)))
        except Exception as e: log("var %s MISSING" % v)
    gs = [g['refPath'].replace(P, '') for g in call('list_graphs', {'blueprint': {'refPath': P}})]
    log("Main States graphs: " + str([g.split('.')[-1] for g in gs if 'Main States' in g]))
    log("functions: " + str([g for g in gs if g.count('.') == 0]))
    log("EG swim calls: " + str([info(r)['type_id'] for r in nodes(P + ':EventGraph') if 'Swim' in info(r)['type_id']]))
    hc = unreal.get_default_object(unreal.load_object(None, '/Game/ThirdPerson/Blueprints/CBP_PC_Hope.CBP_PC_Hope_C')).get_editor_property('character_movement')
    for pn in ('surface_eye_clearance', 'surface_swim_eye_clearance', 'swim_capsule_half_height'):
        try: log("Hope %s = %s" % (pn, hc.get_editor_property(pn)))
        except Exception as e: log("Hope %s err" % pn)
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
