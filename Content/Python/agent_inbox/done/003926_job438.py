import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump438.txt", "w", encoding="utf-8").write("\n".join(out))
P = '/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed1.ABP_Unarmed1'
G = P + ':AnimGraph.AnimGraphNode_StateMachine_1.Main States'
try:
    for r in nodes(G):
        x = info(r); log("%s [%s] pos=%s" % (r.split('.')[-1], x['type_id'], x.get('position')))
    allt = types(G, '')
    log("n types %d" % len(allt))
    log(str([t for t in allt if any(k in t for k in ('State', 'Alias', 'Conduit', 'Transition', 'Entry'))][:40]))
    T = P + ':AnimGraph.AnimGraphNode_StateMachine_1.Main States.AnimStateTransitionNode_0.Transition'
    for r in nodes(T):
        x = info(r); log("T0 %s [%s]" % (r.split('.')[-1], x['type_id']))
    try: log(call('list_toolsets', {}))
    except Exception as e: log("toolsets err " + str(e)[:100])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
