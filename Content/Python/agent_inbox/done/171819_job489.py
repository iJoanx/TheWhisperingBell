import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump489.txt", "w", encoding="utf-8").write("\n".join(out))
P = '/Game/ThirdPerson/Blueprints/CBP_PC_Hope.CBP_PC_Hope'
EG = P + ':EventGraph'
try:
    for n in ('K2Node_CustomEvent_7', 'K2Node_CustomEvent_3', 'K2Node_CustomEvent_1', 'K2Node_CustomEvent_6'):
        r = EG + '.' + n
        try:
            pr = getprops(r, ['CustomFunctionName', 'FunctionFlags'])
            log("%s %s" % (n, pr))
        except Exception as e: log("%s err %s" % (n, str(e)[:200]))
    for n in ('K2Node_PlayMontage_0', 'K2Node_PlayMontage_1', 'K2Node_Timeline_0', 'K2Node_CallFunction_47', 'K2Node_CallFunction_0'):
        try:
            i = info(EG + '.' + n)
            log("%s %s" % (n, [(p['name'], p.get('value')) for p in i['input_pins'] if p.get('value') not in (None, '')]))
        except Exception as e: log("%s err %s" % (n, str(e)[:150]))
    i = info(P + ':Teleport Player.K2Node_CallFunction_0')
    log("TeleportPlayer SetMovementMode %s" % [(p['name'], p.get('value')) for p in i['input_pins']])
    i = info(P + ':Teleport Player.K2Node_CallFunction_60')
    log("TeleportPlayer SetActorLocation %s" % [(p['name'], p.get('value')) for p in i['input_pins']])
    bp = unreal.load_asset(P.split('.')[0])
    cdo = unreal.get_default_object(bp.generated_class())
    for n in ('replicates', 'replicate_movement'):
        try: log("%s=%s" % (n, cdo.get_editor_property(n)))
        except Exception as e: log("%s err" % n)
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
