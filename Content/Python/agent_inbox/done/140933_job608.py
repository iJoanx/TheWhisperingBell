import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump608.txt", "w", encoding="utf-8").write("\n".join(out))
P = '/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry.BP_WB_Sewer_Entry'; CS = P + ':UserConstructionScript'
def ip(ref, names): return [p for p in info(ref)['input_pins'] if p['name'] in names][0]
try:
    old = CS + '.K2Node_CallFunction_0'; rot = CS + '.K2Node_CallFunction_2'
    pos = info(old)['position']
    t = [x if isinstance(x, str) else x.get('type_id') for x in types(CS, 'SetWorldLocation')]
    t = [x for x in t if x.endswith('|SetWorldLocation')]
    log("type: %s" % t)
    nw = node(CS, t[0], pos['x'], pos['y'])
    isv = info(CS + '.K2Node_MacroInstance_0')
    connect([p for p in isv['output_pins'] if p['name'] == 'Is Valid'][0], [p for p in info(nw)['input_pins'] if p['type_id'] == 'Exec'][0])
    connect([p for p in info(CS + '.K2Node_VariableGet_1')['output_pins']][0], ip(nw, ('self', 'Target')))
    connect([p for p in info(CS + '.K2Node_CallFunction_1')['output_pins'] if p['name'] == 'ReturnValue'][0], ip(nw, ('NewLocation',)))
    try: setv(ip(nw, ('bTeleport',)), 'true')
    except Exception as e: log("teleport %s" % e)
    call('delete_node', {'node': {'refPath': old}})
    call('delete_node', {'node': {'refPath': rot}})
    log("compile: %s" % compile_bp(P))
    log(dumpnodes(CS))
    log("(not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-2000:])
