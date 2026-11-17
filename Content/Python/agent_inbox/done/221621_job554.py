import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump554.txt", "w", encoding="utf-8").write("\n".join(out))
MEL = unreal.MaterialEditingLibrary; MP = unreal.MaterialProperty
try:
    pp = '/Game/Water/M_PP_Underwater_Sea'
    m = unreal.load_asset(pp); unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(m)
    root = MEL.get_material_property_input_node(m, MP.MP_EMISSIVE_COLOR)
    inner = MEL.get_inputs_for_material_expression(m, root)[1]
    tinted = dict(zip(MEL.get_material_expression_input_names(inner), MEL.get_inputs_for_material_expression(m, inner)))['A']   # scene x tint
    assert tinted.get_class().get_name() == 'MaterialExpressionMultiply', tinted.get_name()
    ins = dict(zip(MEL.get_material_expression_input_names(tinted), MEL.get_inputs_for_material_expression(m, tinted)))
    day = ins['B']
    assert day.get_class().get_name() == 'MaterialExpressionConstant3Vector', day.get_name()
    x = day.get_editor_property('material_expression_editor_x'); y = day.get_editor_property('material_expression_editor_y')
    night = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, x - 250, y + 120)
    night.set_editor_property('parameter_name', 'NightTint'); night.set_editor_property('default_value', unreal.LinearColor(0.15, 0.3, 0.6, 1.0))
    elev = MEL.create_material_expression(m, unreal.MaterialExpressionCollectionParameter, x - 250, y + 260)
    elev.set_editor_property('collection', unreal.load_asset('/Game/NightSky/MPC_Date')); elev.set_editor_property('parameter_name', 'Elevation')
    lerp = MEL.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, x + 200, y + 60)
    MEL.connect_material_expressions(night, 'RGB', lerp, 'A')
    MEL.connect_material_expressions(day, '', lerp, 'B')
    MEL.connect_material_expressions(elev, '', lerp, 'Alpha')
    MEL.connect_material_expressions(lerp, '', tinted, 'B')
    lerp.set_editor_property('desc', 'Underwater tint: NightTint at night -> day cyan (MPC_Date.Elevation)')
    MEL.recompile_material(m)
    chk = dict(zip(MEL.get_material_expression_input_names(tinted), MEL.get_inputs_for_material_expression(m, tinted)))['B']
    log("sea: scene tint = lerp(NightTint, day cyan, Elevation) -> %s (not saved)" % (chk.get_name() if chk else None))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
