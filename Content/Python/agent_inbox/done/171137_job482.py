import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump482.txt", "w", encoding="utf-8").write("\n".join(out))
P = '/Game/Characters/Mannequins/Anims/Unarmed/ABP_PC_Hope.ABP_PC_Hope'
try:
    g = P + ':SmoothGroundSpeed'
    for f in ('Max', 'max', 'FMax', 'Greater', 'float>'):
        try:
            r = types(g, f)
            log("%s: %s" % (f, [t if isinstance(t, str) else t.get('type_id') for t in r][:40]))
        except Exception as e: log("%s ERR %s" % (f, str(e)[:200]))
    log("nodes in fn:\n" + dumpnodes(g))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
