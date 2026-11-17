import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump474.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    for P in ('/Game/Characters/Mannequins/Anims/Unarmed/ABP_PC_Hope.ABP_PC_Hope', '/Game/Characters/Mannequins/Anims/Unarmed/ABP_PC_GolKosh.ABP_PC_GolKosh'):
        bp = unreal.load_asset(P.split('.')[0])
        log("==== " + P)
        log("parent: %s" % bp.get_editor_property('parent_class').get_name())
        gs = unreal.BlueprintEditorLibrary.find_event_graph(bp)
        try:
            graphs = call('list_graphs', {'blueprint': {'refPath': P}})
            log("graphs: %s" % graphs)
        except Exception as e:
            log("list_graphs err %s" % str(e)[:200])
        for g in ('EventGraph',):
            try:
                log("-- %s\n%s" % (g, dumpnodes(P + ':' + g)))
            except Exception as e:
                log("dump %s err %s" % (g, str(e)[:200]))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
