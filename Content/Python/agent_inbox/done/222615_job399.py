import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
P = '/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed1.ABP_Unarmed1'
try:
    cmc = unreal.TWBCharacterMovementComponent if hasattr(unreal, 'TWBCharacterMovementComponent') else None
    out.append("new C++ built: IsFloatingAtSurface %s, GetSurfaceSwimAlpha %s, OnSwimStroke %s" % (
        hasattr(cmc, 'is_floating_at_surface'), hasattr(cmc, 'get_surface_swim_alpha'), 'on_swim_stroke' in dir(cmc) if cmc else None))
    ag = P + ':AnimGraph'
    for r in nodes(ag):
        o = unreal.find_object(None, r)
        x = info(r)
        links = []
        for p in x['input_pins']:
            for c in (p.get('connected_pins') or []): links.append("%s<-%s.%s" % (p['name'], c['node']['refPath'].split('.')[-1], c.get('name', '')))
        out.append("AG %s [%s] %s" % (r.split('.')[-1], o.get_class().get_name(), links))
    for q in ('Blend Poses by bool', 'Blendspace Player', 'BlendSpace Player', 'Blend Poses', 'Inertialization'):
        try: out.append("TYPES %s: %s" % (q, [c.get('type_id') if isinstance(c, dict) else c for c in types(ag, q)][:10]))
        except Exception as e: out.append("types err %s %s" % (q, str(e)[:150]))
    out.append("=== EventGraph\n" + str(call('read_graph_dsl', {'graph': {'refPath': P + ':EventGraph'}}))[:7000])
    bp = unreal.load_asset(P)
    out.append("vars: %s" % [str(v) for v in unreal.BlueprintEditorLibrary.get_editor_property(bp, 'new_variables')] if False else '')
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump399.txt", "w", encoding="utf-8").write("\n".join(out))
