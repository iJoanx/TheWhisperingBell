import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump551.txt", "w", encoding="utf-8").write("\n".join(out))
MEL = unreal.MaterialEditingLibrary; MP = unreal.MaterialProperty
aes = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
try:
    date = unreal.load_asset('/Game/NightSky/MPC_Date')
    for pp in ('/Game/Water/M_PP_Underwater_Sea', '/Game/Water/M_PP_Underwater_Sewage'):
        m = unreal.load_asset(pp); name = pp.split('/')[-1]
        aes.close_all_editors_for_asset(m)
        root = MEL.get_material_property_input_node(m, MP.MP_EMISSIVE_COLOR)
        inner = MEL.get_inputs_for_material_expression(m, root)[1]
        mul = dict(zip(MEL.get_material_expression_input_names(inner), MEL.get_inputs_for_material_expression(m, inner)))['B']
        assert mul.get_class().get_name() == 'MaterialExpressionMultiply', mul.get_name()
        ins = dict(zip(MEL.get_material_expression_input_names(mul), MEL.get_inputs_for_material_expression(m, mul)))
        old = ins['B']
        x = mul.get_editor_property('material_expression_editor_x'); y = mul.get_editor_property('material_expression_editor_y')
        elev = MEL.create_material_expression(m, unreal.MaterialExpressionCollectionParameter, x - 420, y + 200)
        elev.set_editor_property('collection', date); elev.set_editor_property('parameter_name', 'Elevation')
        night = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, x - 420, y + 120)
        night.set_editor_property('parameter_name', 'NightFogBrightness'); night.set_editor_property('default_value', 0.05)
        lerp = MEL.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, x - 200, y + 140)
        lerp.set_editor_property('const_b', 1.0)
        MEL.connect_material_expressions(night, '', lerp, 'A')
        MEL.connect_material_expressions(elev, '', lerp, 'Alpha')
        MEL.connect_material_expressions(lerp, '', mul, 'B')
        lerp.set_editor_property('desc', 'Fog brightness: NightFogBrightness at night -> 1 by day (MPC_Date.Elevation)')
        if old is not None and old.get_class().get_name() == 'MaterialExpressionCollectionParameter':
            MEL.delete_material_expression(m, old); log("%s: removed the UnderwaterLight node" % name)
        MEL.recompile_material(m)
        chk = dict(zip(MEL.get_material_expression_input_names(mul), MEL.get_inputs_for_material_expression(m, mul)))['B']
        log("%s: fog colour x lerp(NightFogBrightness, 1, MPC_Date.Elevation) -> %s (not saved)" % (name, chk.get_name() if chk else None))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
