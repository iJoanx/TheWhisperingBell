import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump446.txt", "w", encoding="utf-8").write("\n".join(out))
P = '/Game/Characters/Mannequins/Anims/Unarmed/ABP_PC_Hope.ABP_PC_Hope'
AG = P + ':AnimGraph'
try:
    log("UpdateSwim:\n" + dumpnodes(P + ':UpdateSwim'))
    # foot IK: no traces while swimming -> ShouldDoIKTrace = NOT(IsFalling OR IsSwimming)
    nt = AG + '.K2Node_CallFunction_1'; vf = AG + '.K2Node_VariableGet_0'
    x = info(nt); log("NOT node: " + x['type_id'])
    a_in = x['input_pins'][0]
    src = a_in['connected_pins'][0]['node']['refPath'] if a_in['connected_pins'] else None
    log("NOT.A <- " + str(src))
    if src and info(src)['type_id'].endswith('GetIsFalling'):
        call('break_pins', {'output_pin': info(vf)['output_pins'][0]['pin_id'], 'input_pin': a_in['pin_id']})
        pos = x['position']
        orn = node(AG, 'Math|Boolean|ORBoolean', pos['x'] - 200, pos['y'])
        ins = info(orn)['input_pins']
        connect(info(vf)['output_pins'][0], ins[0])
        gs = node(AG, 'Variables|Default|GetIsSwimming', info(vf)['position']['x'], info(vf)['position']['y'] + 60)
        connect(info(gs)['output_pins'][0], ins[1])
        connect(info(orn)['output_pins'][0], a_in)
        log("ShouldDoIKTrace = NOT(IsFalling OR IsSwimming)")
    else:
        log("already changed / unexpected, left alone")
    compile_bp(P); log("compiled (not saved)")
    log(dumpnodes(AG))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
