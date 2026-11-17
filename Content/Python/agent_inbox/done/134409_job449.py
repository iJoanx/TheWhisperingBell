import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump449.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    mel = unreal.MaterialEditingLibrary
    mat = unreal.load_asset('/Game/Level/Streets/Materials/M_Master_Water')
    ex = [e for e in unreal.ObjectIterator(unreal.MaterialExpression) if e.get_outer() == mat]
    names = {str(e.get_editor_property('parameter_name')) for e in ex if isinstance(e, unreal.MaterialExpressionScalarParameter)}
    bc = mel.get_material_property_input_node(mat, unreal.MaterialProperty.MP_BASE_COLOR)
    X = bc.get_editor_property('material_expression_editor_x'); Y = bc.get_editor_property('material_expression_editor_y')
    def sp(name, v, dy):
        e = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, X, Y + dy)
        e.set_editor_property('parameter_name', name); e.set_editor_property('default_value', v); e.set_editor_property('group', 'Surface')
        return e
    if 'WaterSpecular' not in names:
        s = sp('WaterSpecular', 0.5, 250)
        mel.connect_material_property(s, '', unreal.MaterialProperty.MP_SPECULAR); log("Specular <- WaterSpecular 0.5")
    if 'WaterRoughness' not in names:
        r = sp('WaterRoughness', 0.06, 330)
        mel.connect_material_property(r, '', unreal.MaterialProperty.MP_ROUGHNESS); log("Roughness <- WaterRoughness 0.06")
    mel.recompile_material(mat); log("recompiled (not saved)")
    SL = unreal.SystemLibrary
    for cv in ('r.ReflectionMethod', 'r.SSR.Quality', 'r.Lumen.Reflections.Allow'):
        try: log("%s = %s" % (cv, SL.get_console_variable_int_value(cv)))
        except Exception: pass
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_class().get_name() == 'BP_DayNightCycle_C':
            log("DayNight components: " + str([c.get_class().get_name() for c in a.get_components_by_class(unreal.ActorComponent)]))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
