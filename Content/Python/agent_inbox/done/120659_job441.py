import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump441.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    m = unreal.get_default_object(unreal.load_object(None, '/Game/ThirdPerson/Blueprints/CBP_PC_Hope.CBP_PC_Hope_C')).get_editor_property('mesh')
    log("Hope anim class: " + str(m.get_editor_property('anim_class').get_path_name()))
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for a in ar.get_assets(unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath('/Script/Engine', 'AnimBlueprint')], recursive_paths=True, package_paths=['/Game'])):
        if 'Hope' in str(a.asset_name) or 'Unarmed1' in str(a.asset_name): log("ABP: " + str(a.package_name))
    for P in ('/Game/Characters/Hope/Blueprints/ABP_PC_Hope.ABP_PC_Hope', '/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed1.ABP_Unarmed1'):
        try:
            cdo = unreal.get_default_object(unreal.load_object(None, P + '_C'))
            have = []
            for v in ('IsSwimming', 'SwimSpeedTier', 'IKAlpha', 'IsClimbing'):
                try: cdo.get_editor_property(v); have.append(v)
                except Exception: pass
            gs = [g['refPath'].replace(P, '') for g in call('list_graphs', {'blueprint': {'refPath': P}})]
            log("%s vars=%s fns=%s SMs=%s" % (P.split('.')[-1], have, [g for g in gs if g.count('.') == 0], sorted(set(g.split('.')[1] for g in gs if g.count('.') >= 1 and 'StateMachine' in g.split('.')[0] + g))[:6]))
        except Exception as e: log("%s err %s" % (P, str(e)[:150]))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
