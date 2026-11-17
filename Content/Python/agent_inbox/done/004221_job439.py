import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump439.txt", "w", encoding="utf-8").write("\n".join(out))
F = '/Game/Characters/Hope/Animations'
P = '/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed1.ABP_Unarmed1'
EG = P + ':EventGraph'
try:
    # --- 1) blend space: SwimSpeedTier 0 idle tread .. 3 sprint stroke ---
    idle = unreal.load_asset(F + '/Hope_Swim_Idle'); fw = unreal.load_asset(F + '/Hope_Swim_Fw')
    if unreal.EditorAssetLibrary.does_asset_exist(F + '/BS_Hope_Swim'):
        bs = unreal.load_asset(F + '/BS_Hope_Swim'); log("BS_Hope_Swim exists, updating")
    else:
        fac = unreal.BlendSpaceFactory1D(); fac.set_editor_property('target_skeleton', idle.get_editor_property('skeleton'))
        bs = unreal.AssetToolsHelpers.get_asset_tools().create_asset('BS_Hope_Swim', F, unreal.BlendSpace1D, fac)
    params = list(bs.get_editor_property('blend_parameters'))
    p0 = params[0]; p0.set_editor_property('display_name', 'SwimSpeedTier'); p0.set_editor_property('min', 0.0); p0.set_editor_property('max', 3.0); p0.set_editor_property('grid_num', 3)
    params[0] = p0; bs.set_editor_property('blend_parameters', params)
    samples = []
    for anim, x, rate in ((idle, 0.0, 1.0), (fw, 1.0, 0.75), (fw, 2.0, 1.0), (fw, 3.0, 1.35)):
        s = unreal.BlendSample(); s.set_editor_property('animation', anim); s.set_editor_property('sample_value', unreal.Vector(x, 0, 0))
        try: s.set_editor_property('rate_scale', rate)
        except Exception as e: log("rate err " + str(e)[:80])
        samples.append(s)
    bs.set_editor_property('sample_data', samples)
    log("BS_Hope_Swim: " + str([(s.get_editor_property('animation').get_name(), s.get_editor_property('sample_value').x, round(s.get_editor_property('rate_scale'), 2)) for s in bs.get_editor_property('sample_data')]))
    # --- 2) ABP: SwimSpeedTier variable, updated every frame after UpdateSwim ---
    try: call('add_variable', {'blueprint': {'refPath': P}, 'name': 'SwimSpeedTier', 'type_name': 'float'}); log("var SwimSpeedTier")
    except Exception as e: log("var: " + str(e)[:120])
    compile_bp(P)
    CODE = '''(fn UpdateSwimTier ()
  (Variables|Default|SetSwimSpeedTier (Swimming|GetSwimSpeedTier (Variables|Default|GetTWBCharacterMovementComponent))))'''
    g = call('add_function_graph', {'blueprint': {'refPath': P}, 'graph_name': 'UpdateSwimTier'})['refPath']
    call('write_graph_dsl', {'graph': {'refPath': g}, 'code': CODE}); log("UpdateSwimTier written")
    compile_bp(P)
    us = [r for r in nodes(EG) if info(r)['type_id'].endswith('|UpdateSwim')][0]
    us_then = [p for p in info(us)['output_pins'] if p['type_id'] == 'Exec'][0]
    pos = info(us)['position']
    cn = node(EG, 'CallFunction|UpdateSwimTier', pos['x'] + 300, pos['y'])
    if us_then['connected_pins']:
        nx_ref = us_then['connected_pins'][0]['node']['refPath']; nx = [p for p in info(nx_ref)['input_pins'] if p['type_id'] == 'Exec'][0]
        call('break_pins', {'output_pin': us_then['pin_id'], 'input_pin': nx['pin_id']})
        connect([p for p in info(cn)['output_pins'] if p['type_id'] == 'Exec'][0], nx)
    connect(us_then, [p for p in info(cn)['input_pins'] if p['type_id'] == 'Exec'][0])
    compile_bp(P); log("UpdateSwimTier called after UpdateSwim; ABP compiled (not saved)")
    log("UpdateSwim chain: " + str(dumpnodes(P + ':UpdateSwim'))[:900])
    # --- 3) float heights on Hope's movement component ---
    hb = unreal.load_asset('/Game/ThirdPerson/Blueprints/CBP_PC_Hope')
    cdo = unreal.get_default_object(unreal.load_object(None, '/Game/ThirdPerson/Blueprints/CBP_PC_Hope.CBP_PC_Hope_C'))
    cmc = cdo.get_editor_property('character_movement')
    cmc.modify()
    cmc.set_editor_property('surface_eye_clearance', 10.0)
    cmc.set_editor_property('surface_swim_eye_clearance', 45.0)
    log("Hope CMC: SurfaceEyeClearance=%s SurfaceSwimEyeClearance=%s" % (cmc.get_editor_property('surface_eye_clearance'), cmc.get_editor_property('surface_swim_eye_clearance')))
    for pn in ('max_swim_speed', 'swim_run_speed', 'swim_sprint_speed'):
        try: log("  %s=%s" % (pn, cmc.get_editor_property(pn)))
        except Exception as e: log("  %s err" % pn)
    hb.modify()
    try: unreal.BlueprintEditorLibrary.compile_blueprint(hb); log("CBP_PC_Hope compiled (not saved)")
    except Exception as e: log("bp compile err " + str(e)[:100])
    log("after compile: %s %s" % (cdo.get_editor_property('character_movement').get_editor_property('surface_eye_clearance'), unreal.get_default_object(unreal.load_object(None, '/Game/ThirdPerson/Blueprints/CBP_PC_Hope.CBP_PC_Hope_C')).get_editor_property('character_movement').get_editor_property('surface_swim_eye_clearance')))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
