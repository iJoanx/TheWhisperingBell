import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump552.txt", "w", encoding="utf-8").write("\n".join(out))
P = '/Game/NightSky/BP_DayNightCycle.BP_DayNightCycle'; F = P + ':UpdateDayNight'
try:
    # blueprint: take out what I added to UpdateDayNight
    X = infos(nodes(F))
    entry = [x for x in X if 'FunctionEntry' in x['node']['refPath']][0]['node']['refPath']
    br = F + '.K2Node_IfThenElse_2'
    added = [x for x in X if 'CallMaterialParameterCollectionFunction' in x['node']['refPath'] or x['type_id'] in ('Math|Float|Lerp', 'Variables|Default|GetUnderwaterNightLight')]
    alpha_getters = [x for x in X if x['type_id'].endswith('GetLocalElevationAlpha') and x['node']['refPath'].split('.')[-1] != 'K2Node_VariableGet_3']
    for x in added + alpha_getters:
        call('delete_node', {'node': x['node']}); log("deleted %s [%s]" % (x['node']['refPath'].split('.')[-1], x['type_id']))
    th = pin(entry, 'then', 'out')
    if not th['connected_pins']:
        connect(th, [p for p in info(br)['input_pins'] if p['type_id'] == 'Exec'][0])
    log("entry -> %s" % [c['node']['refPath'].split('.')[-1] for c in pin(entry, 'then', 'out')['connected_pins']])
    try: call('remove_variable', {'blueprint': {'refPath': P}, 'name': 'UnderwaterNightLight'}); log("removed variable UnderwaterNightLight")
    except Exception as e:
        try: call('delete_variable', {'blueprint': {'refPath': P}, 'name': 'UnderwaterNightLight'}); log("deleted variable UnderwaterNightLight")
        except Exception as e2: log("variable not removed: %s / %s" % (str(e)[:80], str(e2)[:80]))
    r = compile_bp(P); log("compiled: %s (not saved)" % str(r)[:200])
    # MPC: drop UnderwaterLight
    mpc = unreal.load_asset('/Game/Water/MPC_Water')
    sc = [p for p in mpc.get_editor_property('scalar_parameters') if str(p.get_editor_property('parameter_name')) != 'UnderwaterLight']
    mpc.modify(); mpc.set_editor_property('scalar_parameters', sc)
    log("MPC_Water scalars: %s" % [str(p.get_editor_property('parameter_name')) for p in mpc.get_editor_property('scalar_parameters')])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
