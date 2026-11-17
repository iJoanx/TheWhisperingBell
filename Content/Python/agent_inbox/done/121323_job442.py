import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump442.txt", "w", encoding="utf-8").write("\n".join(out))
P = '/Game/Characters/Mannequins/Anims/Unarmed/ABP_PC_Hope.ABP_PC_Hope'
try:
    gs = [g['refPath'] for g in call('list_graphs', {'blueprint': {'refPath': P}})]
    for g in gs:
        if 'Main States' not in g or g.endswith('Main States'): continue
        short = g.replace(P + ':AnimGraph.AnimGraphNode_StateMachine_1.Main States.', '')
        try: log("== %s\n%s" % (short, dumpnodes(g)))
        except Exception as e: log("== %s err %s" % (short, str(e)[:120]))
    # state machine node objects (aliases, transitions) via editor objects
    sm_graph = unreal.find_object(None, P + ':AnimGraph.AnimGraphNode_StateMachine_1.Main States')
    log("sm graph obj: %s" % sm_graph)
    if sm_graph:
        for n in sm_graph.get_editor_property('nodes'):
            s = "%s [%s]" % (n.get_name(), n.get_class().get_name())
            for pn in ('state_name', 'state_alias_name', 'b_global_alias', 'crossfade_duration', 'priority_order'):
                try: s += " %s=%s" % (pn, n.get_editor_property(pn))
                except Exception: pass
            try: s += " title=" + str(n.get_node_title(unreal.NodeTitleType.FULL_TITLE))
            except Exception: pass
            log(s)
    cdo = unreal.get_default_object(unreal.load_object(None, P + '_C'))
    log("BS: %s" % unreal.load_asset('/Game/Characters/Hope/Animations/BS_Hope_Swim').get_editor_property('sample_data'))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
