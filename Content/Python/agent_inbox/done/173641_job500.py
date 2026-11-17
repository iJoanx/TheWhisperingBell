import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal, json
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump500.txt", "w", encoding="utf-8").write("\n".join(out))
B = '/Game/ThirdPerson/Blueprints/'
BK = '/Game/ThirdPerson/Blueprints/Backup_Familiars/'
RATS = ('CBP_Familiar_Rat', 'CBP_Rat_Aalayah', 'CBP_Rat_Cookie', 'CBP_Rat_Milka')
EAL = unreal.EditorAssetLibrary
SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
PROPS = ('relative_location', 'relative_rotation', 'relative_scale3d', 'target_arm_length', 'socket_offset', 'target_offset', 'use_pawn_control_rotation',
         'field_of_view', 'skeletal_mesh_asset', 'anim_class', 'static_mesh', 'capsule_half_height', 'capsule_radius', 'visible', 'hidden_in_game', 'owner_no_see', 'only_owner_see', 'attach_parent', 'enable_camera_lag', 'enable_camera_rotation_lag')
def comps(bp):
    res = {}
    for hd in SDS.k2_gather_subobject_data_for_blueprint(bp):
        d = unreal.SubobjectDataBlueprintFunctionLibrary.get_data(hd)
        obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(d)
        if obj is None or not isinstance(obj, unreal.ActorComponent): continue
        name = str(unreal.SubobjectDataBlueprintFunctionLibrary.get_variable_name(d))
        inh = unreal.SubobjectDataBlueprintFunctionLibrary.is_inherited_component(d) if hasattr(unreal.SubobjectDataBlueprintFunctionLibrary, 'is_inherited_component') else None
        p = {}
        for k in PROPS:
            try:
                v = obj.get_editor_property(k)
                p[k] = v.get_path_name() if hasattr(v, 'get_path_name') else str(v)
            except Exception: pass
        res[name] = {'class': obj.get_class().get_name(), 'inherited': inh, 'props': p}
    return res
try:
    # 1) backups (originals untouched)
    if not EAL.does_directory_exist(BK): EAL.make_directory(BK)
    for r in RATS:
        dst = BK + r + '_Backup'
        if EAL.does_asset_exist(dst): log("backup exists: " + dst); continue
        ok = EAL.duplicate_asset(B + r, dst); log("duplicated %s -> %s : %s" % (r, dst, bool(ok)))
    # backup kids point at the backup rat so the backup keeps the full old chain
    brat = unreal.load_asset(BK + 'CBP_Familiar_Rat_Backup')
    for r in RATS[1:]:
        b = unreal.load_asset(BK + r + '_Backup')
        unreal.BlueprintEditorLibrary.reparent_blueprint(b, brat.generated_class())
        unreal.BlueprintEditorLibrary.compile_blueprint(b)
        log("backup %s now parented to CBP_Familiar_Rat_Backup" % r)
    # 2) component snapshot of masters and originals
    snap = {}
    for n in ('BP_Master_PC', 'BP_Master_Familiar') + RATS:
        snap[n] = comps(unreal.load_asset(B + n))
        log("== %s: %s" % (n, {k: (v['class'], v['inherited']) for k, v in snap[n].items()}))
    open(D + "snap500_before.json", "w").write(json.dumps(snap, indent=1))
    # 3) familiar-only variables used by the rats?
    for r in RATS:
        P = B + r + '.' + r
        hits = []
        for g in call('list_graphs', {'blueprint': {'refPath': P}}):
            for x in infos(nodes(g['refPath'])):
                t = x['type_id']
                if any(t.endswith(s) for s in ('|GetRun', '|SetRun', '|GetRunSpeed', '|SetRunSpeed', '|GetRunSpeedDelta', '|SetRunSpeedDelta', '|GetRoll', '|SetRoll')):
                    hits.append((g['refPath'].split(':')[-1], t))
        try: vs = call('list_variables', {'blueprint': {'refPath': P}})
        except Exception as e: vs = str(e)[:80]
        log("%s: own vars=%s ; uses familiar-only vars: %s" % (r, vs, hits))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
