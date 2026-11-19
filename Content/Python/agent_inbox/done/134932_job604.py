import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump604.txt", "w", encoding="utf-8").write("\n".join(out))
PKG = '/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry'
P = PKG + '.BP_WB_Sewer_Entry'; UE_ = P + ':UseEntry'
try:
    try: log("BP_WB_Sewer parent: %s" % call('get_parent', {'blueprint': {'refPath': '/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer.BP_WB_Sewer'}}))
    except Exception as e: log("BP_WB_Sewer parent err %s" % str(e)[:200])
    bp = unreal.load_asset(PKG)
    SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SL = unreal.SubobjectDataBlueprintFunctionLibrary
    def handles(): return {str(SL.get_variable_name(SL.get_data(x))): x for x in SDS.k2_gather_subobject_data_for_blueprint(bp)}
    hs = handles()
    if 'Ladder' in hs:
        log("Ladder already exists"); lad_h = hs['Ladder']
    else:
        params = unreal.AddNewSubobjectParams(parent_handle=hs['Capsule'], new_class=unreal.StaticMeshComponent, blueprint_context=bp)
        r = SDS.add_new_subobject(params)
        lad_h = r[0] if isinstance(r, tuple) else r
        log("add result: %s" % (r,))
        SDS.rename_subobject(lad_h, unreal.Text("Ladder"))
        hs = handles(); lad_h = hs['Ladder']
    lad = SL.get_object_for_blueprint(SL.get_data(lad_h), bp)
    sb = SL.get_object_for_blueprint(SL.get_data(hs['SewerBox']), bp)
    lad.set_editor_property('static_mesh', unreal.load_asset('/Game/Sewers/Meshes/SM_Ladder'))
    lad.set_editor_property('relative_location', unreal.Vector(0, 0, -90))   # foot on the floor (capsule half height 90)
    lad.set_editor_property('body_instance', sb.get_editor_property('body_instance'))   # same interaction collision as the old cube
    log("ladder: mesh=%s rel=%s profile=%s enabled=%s" % (lad.static_mesh.get_name(), lad.get_editor_property('relative_location'), lad.get_collision_profile_name(), lad.get_collision_enabled()))
    log("compile1: %s" % compile_bp(P))
    # repoint UseEntry: SewerBox getter -> Ladder getter
    old = UE_ + '.K2Node_VariableGet_21'
    oi = info(old)
    tgt = [c for p in oi['output_pins'] for c in (p.get('connected_pins') or [])]
    ts = [t if isinstance(t, str) else t.get('type_id') for t in types(UE_, 'Ladder')]
    log("ladder getter types: %s" % ts)
    gt = [t for t in ts if t.endswith('GetLadder')][0]
    pos = oi['position']
    nn = node(UE_, gt, pos['x'], pos['y'] + 60)
    outp = info(nn)['output_pins'][0]
    for c in tgt:
        call('connect_pins', {'output_pin': outp['pin_id'], 'input_pin': c['pin_id'] if 'pin_id' in c else c})
    call('delete_node', {'node': {'refPath': old}})
    # remove the invisible cube
    r = SDS.delete_subobject(hs['DefaultSceneRoot'], hs['SewerBox'], bp)
    log("delete SewerBox: %s" % (r,))
    log("compile2: %s" % compile_bp(P))
    log("\n== UseEntry now\n%s" % dumpnodes(UE_))
    log("components now: %s" % list(handles().keys()))
    log("(not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-2000:])
