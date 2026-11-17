import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump437.txt", "w", encoding="utf-8").write("\n".join(out))
P = '/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed1.ABP_Unarmed1'
try:
    gs = [g['refPath'] for g in call('list_graphs', {'blueprint': {'refPath': P}})]
    for g in gs: log("G " + g.replace(P, ''))
    sms = [g for g in gs if g.count('.') == 2 and 'StateMachine' in g]
    for g in sms:
        log("== SM " + g.replace(P, ''))
        try:
            for r in nodes(g):
                x = info(r); log("   %s [%s]" % (r.split('.')[-1], x['type_id']))
        except Exception as e: log("   err " + str(e)[:150])
        try: log("   types: " + str([t for t in types(g, 'State') + types(g, 'Alias') + types(g, 'Conduit') if 'Anim' in t or 'State' in t][:15]))
        except Exception as e: log("   types err " + str(e)[:150])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
