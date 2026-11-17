import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump450.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    mel = unreal.MaterialEditingLibrary
    mat = unreal.load_asset('/Game/Level/Streets/Materials/M_Master_Water')
    for e in [e for e in unreal.ObjectIterator(unreal.MaterialExpression) if e.get_outer() == mat]:
        if isinstance(e, unreal.MaterialExpressionScalarParameter) and str(e.get_editor_property('parameter_name')) in ('WaterSpecular', 'WaterRoughness'):
            n = str(e.get_editor_property('parameter_name'))
            mel.delete_material_expression(mat, e); log("deleted " + n)
    mel.recompile_material(mat)
    log("Specular <- %s, Roughness <- %s (recompiled, not saved)" % (mel.get_material_property_input_node(mat, unreal.MaterialProperty.MP_SPECULAR), mel.get_material_property_input_node(mat, unreal.MaterialProperty.MP_ROUGHNESS)))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
