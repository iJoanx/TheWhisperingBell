import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump488.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    P = '/Game/ThirdPerson/Blueprints/CBP_PC_Hope.CBP_PC_Hope'
    gr = call('list_graphs', {'blueprint': {'refPath': P}})
    log("graphs: %s" % [g['refPath'].split(':')[-1] for g in gr])
    for g in gr:
        r = g['refPath']
        log("==== " + r.split(':')[-1])
        try: log(dumpnodes(r))
        except Exception as e: log("ERR %s" % str(e)[:200])
    try:
        cmps = call('list_components', {'blueprint': {'refPath': P}})
        log("components: %s" % str(cmps)[:1500])
    except Exception as e: log("components err %s" % str(e)[:150])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
