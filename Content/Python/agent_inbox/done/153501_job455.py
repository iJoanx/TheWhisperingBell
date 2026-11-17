import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump455.txt", "w", encoding="utf-8").write("\n".join(out))
P = '/Game/Characters/Mannequins/Anims/Unarmed/ABP_PC_GolKosh.ABP_PC_GolKosh'
try:
    cdo = unreal.get_default_object(unreal.load_object(None, P + '_C'))
    have = []
    for v in ('IsSwimming', 'SwimSpeedTier', 'SwimAlpha', 'IKAlpha', 'IsFalling', 'Velocity', 'MovementComponent', 'TWBCharacterMovementComponent', 'Character'):
        try: cdo.get_editor_property(v); have.append(v)
        except Exception: pass
    log("vars: " + str(have))
    gs = [g['refPath'].replace(P, '') for g in call('list_graphs', {'blueprint': {'refPath': P}})]
    log("graphs: " + str([g for g in gs if g.count('.') <= 2]))
    log("SM states: " + str([g.split('.')[-1] for g in gs if 'StateNode' in g]))
    log(dumpnodes(P + ':AnimGraph'))
    eg = call('read_graph_dsl', {'graph': {'refPath': P + ':EventGraph'}})
    log("EG:\n" + str(eg.get('code', eg) if isinstance(eg, dict) else eg)[:3500])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
