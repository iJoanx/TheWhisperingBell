import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump508.txt", "w", encoding="utf-8").write("\n".join(out))
P = '/Game/Menus/WB_Options.WB_Options'; EG = P + ':EventGraph'
CYC = 'TWB|AnimationStyle|CycleAnimStepRate'; TXT = 'TWB|AnimationStyle|GetAnimStepRateText'
GETV = 'Variables|WB_Options|GetAnimStyleText'; SETT = 'Widget|SetText(Text)'
def ex_in(ref): return [p for p in info(ref)['input_pins'] if p['type_id'] == 'Exec'][0]
def ex_out(ref): return [p for p in info(ref)['output_pins'] if p['type_id'] == 'Exec'][0]
def connected(x): return any(p.get('connected_pins') for p in x['input_pins'] + x['output_pins'])
try:
    # clean up the half-built nodes from the failed attempt
    for x in infos(nodes(EG)):
        t = x['type_id']
        if t == 'Class|Factory|SetText' or (t in (GETV, TXT, SETT) and not connected(x)):
            call('delete_node', {'node': x['node']}); log("deleted leftover " + t)
    log("SetText pins: %s" % [(p['name'], p['type_id']) for p in tpins(EG, SETT)['input_pins']] if isinstance(tpins(EG, SETT), dict) else tpins(EG, SETT))
    def settext_after(prev_exec, x, y):
        st = node(EG, SETT, x, y)
        gv = node(EG, GETV, x - 220, y + 120)
        tx = node(EG, TXT, x - 220, y + 200)
        ins = info(st)['input_pins']
        tgt = [p for p in ins if p['type_id'] != 'Exec' and p['name'] != 'InText'][0]
        connect(info(gv)['output_pins'][0], tgt)
        connect(pin(tx, 'ReturnValue', 'out'), pin(st, 'InText', 'in'))
        connect(prev_exec, ex_in(st))
    evs = {info(r)['type_id']: r for r in nodes(EG) if 'OnClicked(Button_Anim' in info(r)['type_id']}
    for k, ev in evs.items():
        d = -1 if 'Left' in k else 1
        cyc = [r for r in nodes(EG) if info(r)['type_id'] == CYC and any(cp['node']['refPath'] == ev for p in info(r)['input_pins'] for cp in (p.get('connected_pins') or []))]
        if cyc: c = cyc[0]
        else:
            p = info(ev)['position']; c = node(EG, CYC, p['x'] + 300, p['y']); connect(ex_out(ev), ex_in(c))
        setv(pin(c, 'Direction', 'in'), d)
        if not ex_out(c)['connected_pins']:
            p = info(c)['position']; settext_after(ex_out(c), p['x'] + 350, p['y'])
        log("%s -> CycleAnimStepRate(%d) -> SetText(AnimStyleText)" % (k, d))
    vs0 = EG + '.K2Node_VariableSet_0'
    assert info(vs0)['type_id'].endswith('Setwindowmode'), info(vs0)['type_id']
    th = pin(vs0, 'then', 'out')
    if not th['connected_pins']:
        p = info(vs0)['position']; settext_after(th, p['x'] + 400, p['y'])
    log("Construct -> ... -> Set windowmode -> SetText(AnimStyleText)")
    r = compile_bp(P); log("compiled: %s (not saved)" % str(r)[:300])
    log(dumpnodes(EG).count('\n'))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
