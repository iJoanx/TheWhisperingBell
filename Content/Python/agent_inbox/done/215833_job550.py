import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump550.txt", "w", encoding="utf-8").write("\n".join(out))
P = '/Game/NightSky/BP_DayNightCycle.BP_DayNightCycle'
try:
    for g in call('list_graphs', {'blueprint': {'refPath': P}}):
        for x in infos(nodes(g['refPath'])):
            if 'CallMaterialParameterCollectionFunction' in x['node']['refPath']:
                vals = {p['name']: (p.get('value'), [c['node']['refPath'].split('.')[-1] for c in (p.get('connected_pins') or [])]) for p in x['input_pins']}
                src = ''
                pv = [p for p in x['input_pins'] if p['name'] == 'ParameterValue'][0]
                for c in (pv.get('connected_pins') or []):
                    src = info(c['node']['refPath'])['type_id']
                log("%s | %s | %s = %s  (from %s)" % (g['refPath'].split(':')[-1], vals.get('Collection', ('?',))[0], vals.get('ParameterName', ('?',))[0], vals.get('ParameterValue', ('?',))[0], src))
    for mp in ('/Game/NightSky/MPC_Date', '/Game/Water/MPC_Water'):
        m = unreal.load_asset(mp)
        log("%s scalars: %s" % (mp, [(str(p.get_editor_property('parameter_name')), p.get_editor_property('default_value')) for p in m.get_editor_property('scalar_parameters')]))
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    log("all MPCs: %s" % [str(a.package_name) for a in ar.get_assets_by_path('/Game', recursive=True) if str(a.asset_class_path.asset_name) == 'MaterialParameterCollection'])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
