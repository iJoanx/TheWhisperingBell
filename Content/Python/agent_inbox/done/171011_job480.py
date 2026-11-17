import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump480.txt", "w", encoding="utf-8").write("\n".join(out))
P = '/Game/Characters/Mannequins/Anims/Unarmed/ABP_PC_Hope.ABP_PC_Hope'
try:
    for gp in ('/Game/ThirdPerson/Blueprints/CBP_PC_Hope', '/Game/ThirdPerson/Blueprints/CBP_PC_GolKosh'):
        log("%s exists=%s" % (gp, unreal.EditorAssetLibrary.does_asset_exist(gp)))
        try:
            cmc = unreal.get_default_object(unreal.load_object(None, gp + '.' + gp.split('/')[-1] + '_C')).get_editor_property('character_movement')
            for n in ('listen_server_network_simulated_smooth_location_time', 'listen_server_network_simulated_smooth_rotation_time', 'network_simulated_smooth_location_time', 'network_simulated_smooth_rotation_time', 'network_smoothing_mode'):
                try: log("  %s = %s" % (n, cmc.get_editor_property(n)))
                except Exception as e: log("  %s ERR %s" % (n, str(e)[:120]))
        except Exception as e: log("  cmc err %s" % str(e)[:200])
    EG = P + ':EventGraph'
    for f in ('FInterpTo', 'IsLocallyControlled', 'GetWorldDeltaSeconds', 'SelectFloat', 'Select', 'float>float'):
        try:
            r = types(EG, f)
            log("types %s: %s" % (f, str([x.get('type_id', x) if isinstance(x, dict) else x for x in (r or [])][:12])[:600]))
        except Exception as e: log("types %s ERR %s" % (f, str(e)[:200]))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
