import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
P = '/Game/Characters/Hope/Blueprints/ABP_Post_Hope.ABP_Post_Hope'
try:
    pkg = unreal.load_asset(P)
    out.append("unsaved changes: %s" % (('/Game/Characters/Hope/Blueprints/ABP_Post_Hope') in [str(p.get_name()) for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]))
    for g in ('OnUpdate', 'EventGraph'):
        try: out.append("=== %s\n%s" % (g, call('read_graph_dsl', {'graph': {'refPath': P + ':' + g}})))
        except Exception as e: out.append("%s dsl err %s" % (g, str(e)[:300]))
    out.append("=== AnimGraph nodes")
    for r in nodes(P + ':AnimGraph'):
        o = unreal.find_object(None, r)
        cls = o.get_class().get_name() if o else '?'
        txt = ''
        try:
            nd = o.get_editor_property('node')
            txt = nd.export_text() if hasattr(nd, 'export_text') else str(nd)
        except Exception as e:
            txt = '(no node struct)'
        x = info(r)
        links = []
        for p in x['input_pins']:
            for c in (p.get('connected_pins') or []): links.append("%s<-%s" % (p['name'], c['node']['refPath'].split('.')[-1]))
        out.append("-- %s [%s] links %s\n   %s" % (r.split('.')[-1], cls, links, txt[:2500]))
    # variables
    bp = unreal.load_asset(P)
    cdo = unreal.get_default_object(bp.generated_class())
    out.append("=== class vars")
    for p in dir(cdo):
        pass
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump379.txt", "w", encoding="utf-8").write("\n".join(out))
