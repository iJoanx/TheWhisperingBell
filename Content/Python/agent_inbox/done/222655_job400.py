import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
P = '/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed1.ABP_Unarmed1'
ag = P + ':AnimGraph'
try:
    for q in ('Blend', 'Space', 'Treading', 'Swimming', 'Sequence', 'Play'):
        try: out.append("TYPES %s: %s" % (q, [c.get('type_id') if isinstance(c, dict) else c for c in types(ag, q)][:40]))
        except Exception as e: out.append("types err %s %s" % (q, str(e)[:150]))
    out.append("StateMachine_1 graph: %s" % [g['refPath'].split(':')[-1] for g in call('list_graphs', {'blueprint': {'refPath': P}})])
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump400.txt", "w", encoding="utf-8").write("\n".join(out))
