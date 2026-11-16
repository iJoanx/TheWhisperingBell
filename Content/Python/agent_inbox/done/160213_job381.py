import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal, collections
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
P = '/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed1.ABP_Unarmed1'
try:
    gs = [g['refPath'] for g in call('list_graphs', {'blueprint': {'refPath': P}})]
    out.append("graphs: %s" % [g.split(':')[-1] for g in gs])
    ag = P + ':AnimGraph'
    cls = collections.Counter()
    for r in nodes(ag):
        o = unreal.find_object(None, r)
        c = o.get_class().get_name()
        cls[c] += 1
        if any(k in c for k in ('IK', 'Foot', 'ControlRig', 'ModifyBone', 'Transform', 'Offset', 'Pelvis', 'Slope', 'Stride', 'Orientation', 'Warp', 'Blend', 'Cache', 'Save', 'Use', 'Inertial')):
            try: txt = o.get_editor_property('node').export_text()
            except Exception: txt = ''
            x = info(r)
            links = []
            for p in x['input_pins']:
                for cc in (p.get('connected_pins') or []): links.append("%s<-%s" % (p['name'], cc['node']['refPath'].split('.')[-1]))
            out.append("-- %s [%s] links %s\n   %s" % (r.split('.')[-1], c, links, txt[:3000]))
    out.insert(1, "AnimGraph node classes: %s" % dict(cls))
    for g in gs:
        n = g.split(':')[-1]
        if n.startswith('AnimGraph'): continue
        try:
            d = str(call('read_graph_dsl', {'graph': {'refPath': g}}))
            if any(k in d for k in ('Trace', 'IK', 'Pelvis', 'Foot', 'foot', 'pelvis', 'Interp')):
                out.append("=== %s\n%s" % (n, d[:6000]))
        except Exception as e: out.append("%s err %s" % (n, str(e)[:150]))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump381.txt", "w", encoding="utf-8").write("\n".join(out))
