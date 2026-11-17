import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump485.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    for P in ('/Game/Characters/Mannequins/Anims/Unarmed/ABP_PC_Hope.ABP_PC_Hope', '/Game/Characters/Mannequins/Anims/Unarmed/ABP_PC_GolKosh.ABP_PC_GolKosh'):
        g = P + ':SmoothGroundSpeed'
        fi = [r for r in nodes(g) if info(r)['type_id'] == 'Math|Interpolation|FInterpTo'][0]
        p = pin(fi, 'InterpSpeed', 'in')
        log("%s pin: %s" % (P.split(".")[-1], p))
        log('after: %s' % pin(fi, 'InterpSpeed', 'in'))
        compile_bp(P)
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
