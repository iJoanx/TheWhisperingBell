import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump481.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    # 1) listen server position smoothing = same as clients use
    for gp in ('/Game/ThirdPerson/Blueprints/CBP_PC_Hope', '/Game/ThirdPerson/Blueprints/CBP_PC_GolKosh'):
        bp = unreal.load_asset(gp); cls = gp + '.' + gp.split('/')[-1] + '_C'
        cmc = unreal.get_default_object(unreal.load_object(None, cls)).get_editor_property('character_movement')
        cmc.modify(); bp.modify()
        cmc.set_editor_property('listen_server_network_simulated_smooth_location_time', 0.1)
        cmc.set_editor_property('listen_server_network_simulated_smooth_rotation_time', 0.05)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        cmc = unreal.get_default_object(unreal.load_object(None, cls)).get_editor_property('character_movement')
        log("%s: listen smooth loc=%.3f rot=%.3f (not saved)" % (gp.split('/')[-1], cmc.get_editor_property('listen_server_network_simulated_smooth_location_time'), cmc.get_editor_property('listen_server_network_simulated_smooth_rotation_time')))
    # 2) ABP speed smoothing for other players' characters
    for P in ('/Game/Characters/Mannequins/Anims/Unarmed/ABP_PC_Hope.ABP_PC_Hope', '/Game/Characters/Mannequins/Anims/Unarmed/ABP_PC_GolKosh.ABP_PC_GolKosh'):
        EG = P + ':EventGraph'
        log("==== " + P.split('.')[-1])
        if any(info(r)['type_id'].endswith('SmoothGroundSpeed') for r in nodes(EG)):
            log("already has SmoothGroundSpeed call, skipping"); continue
        mx = [t if isinstance(t, str) else t.get('type_id') for t in types(EG, 'Max')]
        mx = [t for t in mx if t.startswith('Math|Float|') and t.endswith('Max')]
        log("max ids: %s" % mx)
        MAX = mx[0] if mx else 'Math|Float|Max'
        try: call('add_variable', {'blueprint': {'refPath': P}, 'name': 'SmoothedGroundSpeed', 'type_name': 'float'}); log("var SmoothedGroundSpeed")
        except Exception as e: log("var: %s" % str(e)[:100])
        compile_bp(P)
        g = call('add_function_graph', {'blueprint': {'refPath': P}, 'graph_name': 'SmoothGroundSpeed'})['refPath']
        ok = False
        for cat in ('Variables|Default', 'Variables'):
            CODE = '''(fn SmoothGroundSpeed ()
  (bind gs (%(c)s|GetGroundSpeed))
  (bind eased (Math|Interpolation|FInterpTo (%(c)s|GetSmoothedGroundSpeed) gs (Utilities|Time|GetWorldDeltaSeconds) 6.0))
  (%(c)s|SetSmoothedGroundSpeed (Math|Float|SelectFloat gs (%(m)s gs eased) (Pawn|IsLocallyControlled (%(c)s|GetCharacter))))
  (%(c)s|SetGroundSpeed (%(c)s|GetSmoothedGroundSpeed)))''' % {'c': cat, 'm': MAX}
            try:
                call('write_graph_dsl', {'graph': {'refPath': g}, 'code': CODE}); log("SmoothGroundSpeed written (%s)" % cat); ok = True; break
            except Exception as e: log("dsl %s: %s" % (cat, str(e)[:300]))
        if not ok: raise Exception("DSL failed")
        compile_bp(P)
        sg = [r for r in nodes(EG) if info(r)['type_id'] == '|SetGroundSpeed'][0]
        thenp = [p for p in info(sg)['output_pins'] if p['name'] == 'then'][0]
        nxt = thenp['connected_pins'][0]
        nxt_in = [p for p in info(nxt['node']['refPath'])['input_pins'] if p['type_id'] == 'Exec'][0]
        call('break_pins', {'output_pin': thenp['pin_id'], 'input_pin': nxt_in['pin_id']})
        pos = info(sg)['position']
        cn = node(EG, 'CallFunction|SmoothGroundSpeed', pos['x'] + 120, pos['y'] + 180)
        ci = info(cn)
        connect(thenp, [p for p in ci['input_pins'] if p['type_id'] == 'Exec'][0])
        connect([p for p in ci['output_pins'] if p['type_id'] == 'Exec'][0], nxt_in)
        log("SetGroundSpeed -> SmoothGroundSpeed -> %s" % nxt['node']['refPath'].split('.')[-1])
        r = compile_bp(P); log("compiled: %s (not saved)" % str(r)[:200])
        log(dumpnodes(g))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
