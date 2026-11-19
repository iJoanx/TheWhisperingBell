import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal, os
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump603.txt", "w", encoding="utf-8").write("\n".join(out))
PKG = '/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry'
P = PKG + '.BP_WB_Sewer_Entry'
try:
    # --- safety: other references to SewerBox
    src = os.path.join(os.path.abspath(unreal.Paths.project_dir()), 'Source')
    hits = []
    for dp, dn, fn in os.walk(src):
        for f in fn:
            if f.endswith(('.h', '.cpp')) and 'SewerBox' in open(os.path.join(dp, f), encoding='utf-8', errors='ignore').read(): hits.append(f)
    log("C++ files mentioning SewerBox: %s" % hits)
    refs = unreal.AssetRegistryHelpers.get_asset_registry().get_referencers(PKG, unreal.AssetRegistryDependencyOptions())
    log("assets referencing BP_WB_Sewer_Entry: %s" % [str(r) for r in refs][:20])
    gr = call('list_graphs', {'blueprint': {'refPath': P}})
    log("graphs: %s" % gr)
    for g in gr if isinstance(gr, list) else []:
        ref = g['refPath'] if isinstance(g, dict) else str(g)
        try:
            hitn = [x for x in nodes(ref) if 'SewerBox' in str(info(x).get('type_id', '')) or 'SewerBox' in str(info(x).get('title', ''))]
            if hitn: log("  SewerBox used in %s: %s" % (ref, hitn))
        except Exception as e: log("  scan %s err %s" % (ref, str(e)[:100]))
    bp = unreal.load_asset(PKG)
    SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SL = unreal.SubobjectDataBlueprintFunctionLibrary
    hs = {str(SL.get_variable_name(SL.get_data(x))): x for x in SDS.k2_gather_subobject_data_for_blueprint(bp)}
    cap = SL.get_object_for_blueprint(SL.get_data(hs['Capsule']), bp)
    sb = SL.get_object_for_blueprint(SL.get_data(hs['SewerBox']), bp)
    log("capsule half height %s radius %s; SewerBox parent=%s" % (cap.get_editor_property('capsule_half_height'), cap.get_editor_property('capsule_radius'), sb.get_attach_parent()))
    log("SewerBox profile=%s responses: %s" % (sb.get_collision_profile_name(), {str(c): str(sb.get_collision_response_to_channel(c)) for c in (unreal.CollisionChannel.ECC_VISIBILITY, unreal.CollisionChannel.ECC_CAMERA, unreal.CollisionChannel.ECC_PAWN, unreal.CollisionChannel.ECC_GAME_TRACE_CHANNEL1, unreal.CollisionChannel.ECC_GAME_TRACE_CHANNEL2)}))
    log("(read only)")
except Exception:
    import traceback; log(traceback.format_exc()[-2000:])
