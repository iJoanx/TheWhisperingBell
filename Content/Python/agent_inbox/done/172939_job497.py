import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump497.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for a in ar.get_assets_by_path('/Game', recursive=True):
        n = str(a.asset_name); cl = str(a.asset_class_path.asset_name)
        pc = str(a.get_tag_value('ParentClass'))
        if any(k in n.lower() for k in ('setting', 'option', 'savegame', 'save_', 'menu', 'gameinstance', '_gi')) or 'SaveGame' in pc or 'GameInstance' in pc or 'GameUserSettings' in pc:
            log("%s [%s] parent=%s" % (a.package_name, cl, pc.split('.')[-1]))
    B = '/Game/ThirdPerson/Blueprints/'
    for n in ('BP_Master_PC', 'BP_Master_Familiar'):
        P = B + n + '.' + n
        log("\n######## " + n)
        bp = unreal.load_asset(B + n)
        cdo = unreal.get_default_object(bp.generated_class())
        for k in ('jump_max_hold_time', 'jump_max_count'):
            try: log("%s=%s" % (k, cdo.get_editor_property(k)))
            except Exception as e: log("%s err" % k)
        cmc = cdo.get_editor_property('character_movement')
        for k in ('jump_z_velocity', 'gravity_scale', 'air_control', 'max_walk_speed'):
            try: log("cmc %s=%s" % (k, cmc.get_editor_property(k)))
            except Exception: pass
        try:
            vs = call('list_variables', {'blueprint': {'refPath': P}})
            log("vars: %s" % str(vs)[:2500])
        except Exception as e: log("vars err %s" % str(e)[:120])
        for g in call('list_graphs', {'blueprint': {'refPath': P}}):
            r = g['refPath']; log("==== " + r.split(':')[-1])
            try: log(dumpnodes(r))
            except Exception as e: log("ERR %s" % str(e)[:150])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
