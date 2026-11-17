import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
B = '/Game/ThirdPerson/Blueprints/'
SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SL = unreal.SubobjectDataBlueprintFunctionLibrary
try:
    for n in ('BP_Master_PC', 'CBP_PC_Hope', 'CBP_PC_GolKosh', 'CBP_PC_Fishgut', 'CBP_Familiar_Bolita', 'CBP_Familiar_Rat', 'CBP_Rat_Milka', 'Backup_Familiars/CBP_Rat_Milka_Backup', 'BP_Master_Familiar'):
        bp = unreal.load_asset(B + n); row = []
        for hd in SDS.k2_gather_subobject_data_for_blueprint(bp):
            d = SL.get_data(hd); o = SL.get_object(d); vn = str(SL.get_variable_name(d))
            if vn == 'MeshOwnerSee':
                m = o.get_editor_property('skeletal_mesh_asset'); a = o.get_editor_property('anim_class')
                row.append("MOS=%s/%s owner=%s" % (m.get_name() if m else None, a.get_name() if a else None, o.get_outermost().get_name()))
            if vn == 'FirstPersonCamera':
                l = o.get_editor_property('relative_location'); s = o.get_editor_property('relative_scale3d')
                row.append("FP=(%.2f,%.2f,%.2f) s%.2f owner=%s" % (l.x, l.y, l.z, s.x, o.get_outermost().get_name()))
        out.append("%s: %s" % (n, " | ".join(row)))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1200:])
open(D + "dump514.txt", "w").write("\n".join(out))
