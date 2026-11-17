import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump434.txt", "w", encoding="utf-8").write("\n".join(out))
P = '/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed1.ABP_Unarmed1'
AG = P + ':AnimGraph'
def p_(r, name, d):
    return [p for p in info(r)['input_pins' if d == 'in' else 'output_pins'] if p['name'] == name][0]
try:
    for n in ('AnimGraphNode_BlendListByBool_0', 'AnimGraphNode_BlendSpacePlayer_0', 'K2Node_VariableGet_3', 'K2Node_VariableGet_4'):
        try: call('delete_node', {'node': {'refPath': AG + '.' + n}}); log("deleted leftover " + n)
        except Exception as e: log("del %s: %s" % (n, str(e)[:100]))
    connect(p_(AG + '.AnimGraphNode_Slot_0', 'Pose', 'out'), p_(AG + '.AnimGraphNode_ControlRig_0', 'Source', 'in'))
    log("Slot -> foot IK reconnected")
    compile_bp(P); log("compiled (not saved)")
    log(dumpnodes(AG))
    # leftover swim functions in the event graph?
    try: log("EG nodes with Swim: " + str([info(r)['type_id'] for r in nodes(P + ':EventGraph') if 'Swim' in info(r)['type_id']]))
    except Exception as e: log(str(e)[:100])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
