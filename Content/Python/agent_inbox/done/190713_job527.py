import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump527.txt", "w", encoding="utf-8").write("\n".join(out))
B = '/Game/ThirdPerson/Blueprints/'
SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SL = unreal.SubobjectDataBlueprintFunctionLibrary
try:
    for n in ('CBP_PC_Hope', 'CBP_PC_GolKosh'):
        bp = unreal.load_asset(B + n)
        hs = SDS.k2_gather_subobject_data_for_blueprint(bp)
        root = hs[0]
        for hd in hs:
            d = SL.get_data(hd); o = SL.get_object_for_blueprint(d, bp); vn = str(SL.get_variable_name(d))
            if o is not None and o.get_class().get_name() == 'TWBWaterFoamComponent':
                cnt = SDS.delete_subobject(root, hd, bp)
                log("%s: removed %s (%s)" % (n, vn, cnt))
            elif vn == 'Mesh' and o is not None:
                o.modify(); o.set_editor_property('render_custom_depth', False)
                log("%s: Mesh render_custom_depth -> %s" % (n, o.get_editor_property('render_custom_depth')))
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        left = [str(SL.get_variable_name(SL.get_data(h))) for h in SDS.k2_gather_subobject_data_for_blueprint(bp)]
        log("%s components now: %s" % (n, left))
    ok = unreal.EditorAssetLibrary.delete_asset('/Game/Water/M_WaterFoam')
    log("deleted /Game/Water/M_WaterFoam: %s" % ok)
    # rat camera info
    bp = unreal.load_asset(B + 'CBP_Familiar_Rat')
    for hd in SDS.k2_gather_subobject_data_for_blueprint(bp):
        d = SL.get_data(hd); o = SL.get_object_for_blueprint(d, bp); vn = str(SL.get_variable_name(d))
        if vn == 'CameraBoom':
            l = o.get_editor_property('relative_location'); so = o.get_editor_property('socket_offset'); to = o.get_editor_property('target_offset')
            log("rat CameraBoom z=%.1f arm=%.1f socket_offset=(%.0f,%.0f,%.0f) target_offset=(%.0f,%.0f,%.0f) collision=%s" % (l.z, o.get_editor_property('target_arm_length'), so.x, so.y, so.z, to.x, to.y, to.z, o.get_editor_property('do_collision_test')))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
