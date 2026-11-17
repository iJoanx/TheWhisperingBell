import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump456.txt", "w", encoding="utf-8").write("\n".join(out))
P = '/Game/Characters/Mannequins/Anims/Unarmed/ABP_PC_GolKosh.ABP_PC_GolKosh'
AG = P + ':AnimGraph'; EG = P + ':EventGraph'
F = '/Game/Characters/Golkosh/Animations'
try:
    # 1) blend space
    idle = unreal.load_asset(F + '/GK_Swim_Idle'); fw = unreal.load_asset(F + '/GK_Swim_Fw')
    if unreal.EditorAssetLibrary.does_asset_exist(F + '/BS_GK_Swim'):
        bs = unreal.load_asset(F + '/BS_GK_Swim')
    else:
        fac = unreal.BlendSpaceFactory1D(); fac.set_editor_property('target_skeleton', idle.get_editor_property('skeleton'))
        bs = unreal.AssetToolsHelpers.get_asset_tools().create_asset('BS_GK_Swim', F, unreal.BlendSpace1D, fac)
    N = unreal.PropertyAccessChangeNotifyMode.ALWAYS
    params = list(bs.get_editor_property('blend_parameters'))
    p0 = params[0]; p0.set_editor_property('display_name', 'SwimSpeedTier'); p0.set_editor_property('min', 0.0); p0.set_editor_property('max', 3.0); p0.set_editor_property('grid_num', 3)
    params[0] = p0; bs.modify(); bs.set_editor_property('blend_parameters', params, N)
    samples = []
    for anim, x, rate in ((idle, 0.0, 1.0), (fw, 1.0, 0.75), (fw, 2.0, 1.0), (fw, 3.0, 1.35)):
        s = unreal.BlendSample(); s.set_editor_property('animation', anim); s.set_editor_property('sample_value', unreal.Vector(x, 0, 0)); s.set_editor_property('rate_scale', rate)
        samples.append(s)
    bs.set_editor_property('sample_data', samples, N)
    log("BS_GK_Swim: " + str([(s.get_editor_property('animation').get_name(), s.get_editor_property('sample_value').x) for s in bs.get_editor_property('sample_data')]))
    # 2) variables
    for n, t in (('IsSwimming', 'bool'), ('SwimSpeedTier', 'float')):
        try: call('add_variable', {'blueprint': {'refPath': P}, 'name': n, 'type_name': t}); log("var " + n)
        except Exception as e: log("var %s: %s" % (n, str(e)[:100]))
    compile_bp(P)
    # 3) UpdateSwim function
    g = call('add_function_graph', {'blueprint': {'refPath': P}, 'graph_name': 'UpdateSwim'})['refPath']
    ok = False
    for cat in ('Variables|Default|GetMovementComponent', 'Variables|References|GetMovementComponent'):
        CODE = '''(fn UpdateSwim ()
  (bind mc (%s))
  (Variables|Default|SetIsSwimming (AI|Components|NavMovement|IsSwimming mc))
  (bind twb (Utilities|Casting|CastToTWBCharacterMovementComponent mc))
  (Variables|Default|SetSwimSpeedTier (Swimming|GetSwimSpeedTier twb))
  (if (Variables|Default|GetIsSwimming)
    (Variables|Default|SetIKAlpha 0.0)))''' % cat
        try:
            call('write_graph_dsl', {'graph': {'refPath': g}, 'code': CODE}); log("UpdateSwim written (%s)" % cat); ok = True; break
        except Exception as e: log("dsl try %s: %s" % (cat, str(e)[:200]))
    if not ok: raise Exception("UpdateSwim DSL failed")
    compile_bp(P)
    # call it at the END of Event Blueprint Update Animation (after IKAlpha is set there)
    ev = [r for r in nodes(EG) if 'UpdateAnimation' in info(r)['type_id'] or info(r)['type_id'].endswith('BlueprintUpdateAnimation')]
    log("events: " + str([info(r)['type_id'] for r in ev]))
    cur = ev[0]; seen = set()
    while True:
        outs = [p for p in info(cur)['output_pins'] if p['type_id'] == 'Exec' and p['connected_pins']]
        if not outs or cur in seen: break
        seen.add(cur)
        nxt = outs[-1]['connected_pins'][0]['node']['refPath']
        cur = nxt
    last = info(cur)
    lout = [p for p in last['output_pins'] if p['type_id'] == 'Exec' and p['name'] in ('then', 'Then', 'execute', 'OutputDelegate') or (p['type_id'] == 'Exec' and not p['connected_pins'])][0]
    log("last node in chain: %s [%s] pin %s" % (cur.split('.')[-1], last['type_id'], lout['name']))
    pos = last['position']
    cn = node(EG, 'CallFunction|UpdateSwim', pos['x'] + 300, pos['y'])
    connect(lout, [p for p in info(cn)['input_pins'] if p['type_id'] == 'Exec'][0])
    log("UpdateSwim called at end of update")
    # 4) foot IK traces off while swimming
    nt = AG + '.K2Node_CallFunction_0'; vf = AG + '.K2Node_VariableGet_0'
    a_in = info(nt)['input_pins'][0]
    if a_in['connected_pins'] and a_in['connected_pins'][0]['node']['refPath'].endswith('K2Node_VariableGet_0'):
        call('break_pins', {'output_pin': info(vf)['output_pins'][0]['pin_id'], 'input_pin': a_in['pin_id']})
        pos = info(nt)['position']
        orn = node(AG, 'Math|Boolean|ORBoolean', pos['x'] - 200, pos['y'])
        ins = info(orn)['input_pins']
        connect(info(vf)['output_pins'][0], ins[0])
        gs_ = node(AG, 'Variables|Default|GetIsSwimming', info(vf)['position']['x'], info(vf)['position']['y'] + 60)
        connect(info(gs_)['output_pins'][0], ins[1])
        connect(info(orn)['output_pins'][0], a_in)
        log("ShouldDoIKTrace = NOT(IsFalling OR IsSwimming)")
    compile_bp(P); log("ABP compiled (not saved)")
    # 5) movement values on CBP_PC_GolKosh (scaled from Hope's to his size / swim poses)
    gp = '/Game/ThirdPerson/Blueprints/CBP_PC_GolKosh'
    hb = unreal.load_asset(gp)
    cmc = unreal.get_default_object(unreal.load_object(None, gp + '.CBP_PC_GolKosh_C')).get_editor_property('character_movement')
    cmc.modify(); hb.modify()
    cmc.set_editor_property('buoyancy', 1.0)
    cmc.set_editor_property('surface_eye_clearance', -6.0)
    cmc.set_editor_property('surface_swim_eye_clearance', 32.0)
    unreal.BlueprintEditorLibrary.compile_blueprint(hb)
    cmc = unreal.get_default_object(unreal.load_object(None, gp + '.CBP_PC_GolKosh_C')).get_editor_property('character_movement')
    log("GolKosh CMC: buoyancy=%s tread=%s swim=%s (not saved)" % (cmc.get_editor_property('buoyancy'), cmc.get_editor_property('surface_eye_clearance'), cmc.get_editor_property('surface_swim_eye_clearance')))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
