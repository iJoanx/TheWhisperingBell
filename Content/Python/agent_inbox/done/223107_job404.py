import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
P = '/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed1.ABP_Unarmed1'
AG = P + ':AnimGraph'
def dump(): open(D + "dump404.txt", "w", encoding="utf-8").write("\n".join(out))
def p_(r, name, d):
    x = info(r)
    return [p for p in x['input_pins' if d == 'in' else 'output_pins'] if p['name'] == name][0]
try:
    bb = AG + '.AnimGraphNode_BlendListByBool_0'
    slot = AG + '.AnimGraphNode_Slot_0'; cr = AG + '.AnimGraphNode_ControlRig_0'
    bsp = None; ga = None
    for r in nodes(AG):
        x = info(r)
        if 'BlendSpacePlayer' in r: bsp = r
        if x['type_id'].endswith('GetSwimAlpha'): ga = r
    out.append("bsp %s ga %s" % (bsp, ga))
    connect(info(bsp)['output_pins'][0], p_(bb, 'BlendPose_0', 'in'))   # 0 = True  -> swim
    connect(info(slot)['output_pins'][0], p_(bb, 'BlendPose_1', 'in'))  # 1 = False -> normal
    connect(info(ga)['output_pins'][0], p_(bsp, 'X', 'in'))
    connect(p_(bb, 'Pose', 'out'), p_(cr, 'Source', 'in'))
    o = unreal.find_object(None, bb)
    try:
        nd = o.get_editor_property('node'); nd.set_editor_property('blend_time', [0.3, 0.3]); o.set_editor_property('node', nd); out.append("blend times 0.3")
    except Exception as e: out.append("blend time err " + str(e)[:200])
    compile_bp(P); out.append("compiled (not saved)")
    for r in (bb, cr, bsp):
        x = info(r); out.append(r.split('.')[-1] + " " + str([(p['name'], p.get('links')) for p in x['input_pins']])[:400])
except Exception:
    import traceback; out.append(traceback.format_exc()[-1800:])
dump(); print("ok")
