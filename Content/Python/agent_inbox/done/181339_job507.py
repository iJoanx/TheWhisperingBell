import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump507.txt", "w", encoding="utf-8").write("\n".join(out))
P = '/Game/Menus/WB_Options.WB_Options'; EG = P + ':EventGraph'
def tid(f, must=None):
    r = [t if isinstance(t, str) else t.get('type_id') for t in types(EG, f)]
    r = [t for t in r if (must is None or must(t))]
    log("types %s -> %s" % (f, r[:8])); return r[0]
def ex_in(ref): return [p for p in info(ref)['input_pins'] if p['type_id'] == 'Exec'][0]
def ex_out(ref): return [p for p in info(ref)['output_pins'] if p['type_id'] == 'Exec'][0]
try:
    compile_bp(P)
    CYC = tid('CycleAnimStepRate'); TXT = tid('GetAnimStepRateText')
    GETV = tid('GetAnimStyleText', lambda t: t.endswith('GetAnimStyleText'))
    SETT = tid('SetText', lambda t: t.endswith('SetText(Text)') or t.endswith('|SetText'))
    evs = {info(r)['type_id']: r for r in nodes(EG) if 'OnClicked(Button_Anim' in info(r)['type_id']}
    log("events: %s" % list(evs))
    def settext_after(prev_exec, x, y):
        st = node(EG, SETT, x, y)
        gv = node(EG, GETV, x - 220, y + 120)
        tx = node(EG, TXT, x - 220, y + 200)
        connect(info(gv)['output_pins'][0], [p for p in info(st)['input_pins'] if p['name'] in ('self', 'Target')][0])
        connect(pin(tx, 'ReturnValue', 'out'), pin(st, 'InText', 'in'))
        connect(prev_exec, ex_in(st))
        return st
    for k, ev in evs.items():
        d = -1 if 'Left' in k else 1
        p = info(ev)['position']
        c = node(EG, CYC, p['x'] + 300, p['y'])
        setv(pin(c, 'Direction', 'in'), d)
        connect(ex_out(ev), ex_in(c))
        settext_after(ex_out(c), p['x'] + 650, p['y'])
        log("%s -> CycleAnimStepRate(%d) -> SetText" % (k, d))
    # on open: show current value (after Construct's last node: Set windowmode)
    vs0 = EG + '.K2Node_VariableSet_0'
    assert info(vs0)['type_id'].endswith('Setwindowmode'), info(vs0)['type_id']
    th = pin(vs0, 'then', 'out')
    assert not th['connected_pins'], "Construct chain continues past Set windowmode"
    p = info(vs0)['position']
    settext_after(th, p['x'] + 400, p['y'])
    log("Construct -> ... -> Set windowmode -> SetText(AnimStyleText)")
    r = call('CompileWidgetBlueprint', {'widgetBlueprint': {'refPath': P}}, 'UMGToolSet.UMGToolSet') if False else compile_bp(P)
    log("compiled: %s (not saved)" % str(r)[:300])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
