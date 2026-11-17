import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
B = '/Game/ThirdPerson/Blueprints/'
SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SL = unreal.SubobjectDataBlueprintFunctionLibrary
try:
    for n in ('CBP_PC_Hope', 'CBP_PC_GolKosh', 'CBP_Familiar_Rat', 'CBP_Rat_Milka', 'Backup_Familiars/CBP_Rat_Milka_Backup'):
        bp = unreal.load_asset(B + n); c = unreal.get_default_object(bp.generated_class()); m = c.get_editor_property('character_movement')
        cap = mesh = None
        for hd in SDS.k2_gather_subobject_data_for_blueprint(bp):
            d = SL.get_data(hd); vn = str(SL.get_variable_name(d)); o = SL.get_object_for_blueprint(d, bp)
            if vn == 'CapsuleComponent': cap = (o.get_editor_property('capsule_half_height'), o.get_editor_property('capsule_radius'))
            if vn == 'Mesh': l = o.get_editor_property('relative_location'); mesh = (l.z, o.get_editor_property('skeletal_mesh_asset').get_name())
        vals = {}
        for k in ('surface_eye_clearance', 'surface_swim_eye_clearance', 'swim_capsule_half_height', 'buoyancy', 'max_swim_speed', 'swim_tilt_pivot_height'):
            try: vals[k] = round(m.get_editor_property(k), 2)
            except Exception: vals[k] = 'n/a'
        out.append("%s: BaseEyeHeight=%.1f capsule(half,radius)=%s mesh z/asset=%s %s" % (n, c.get_editor_property('base_eye_height'), cap, mesh, vals))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1200:])
open(D + "dump524.txt", "w").write("\n".join(out))
