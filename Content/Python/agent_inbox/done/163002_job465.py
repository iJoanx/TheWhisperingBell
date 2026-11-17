import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump465.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    mel = unreal.MaterialEditingLibrary
    mat = unreal.load_asset('/Game/Water/M_WaterFoam')
    ex = [e for e in unreal.ObjectIterator(unreal.MaterialExpression) if e.get_outer() == mat]
    cu = [e for e in ex if isinstance(e, unreal.MaterialExpressionCustom)][0]
    names = [str(i.get_editor_property('input_name')) for i in cu.get_editor_property('inputs')]
    src = dict(zip(names, mel.get_inputs_for_material_expression(mat, cu)))
    code = cu.get_editor_property('code')
    old = "return saturate(max(foam, max(contactLine, hug))) * Amount;"
    if old in code:
        code = code.replace(old, """// fade the soft foam when looking along the water (edge-on it would read as a hard sheet); keep the contact line
float graze = saturate(abs(V.z) * GrazeFade);
contactLine *= lerp(0.6, 1.0, graze);
return saturate(max(max(foam, hug) * graze, contactLine)) * Amount;""")
    cu.set_editor_property('code', code)
    if 'V' not in names:
        cv = mel.create_material_expression(mat, unreal.MaterialExpressionCameraVectorWS, -1400, -380)
        gf = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -1400, 1430)
        gf.set_editor_property('parameter_name', 'GrazeFade'); gf.set_editor_property('default_value', 3.0); gf.set_editor_property('group', 'Foam')
        names += ['V', 'GrazeFade']; src['V'] = cv; src['GrazeFade'] = gf
        ins = []
        for n in names:
            ci = unreal.CustomInput(); ci.set_editor_property('input_name', n); ins.append(ci)
        cu.set_editor_property('inputs', ins)
        for n in names:
            if src.get(n) is None or not mel.connect_material_expressions(src[n], '', cu, n): log("connect fail " + n)
    mel.recompile_material(mat)
    srcs = mel.get_inputs_for_material_expression(mat, cu)
    log("graze fade added; unconnected inputs: %d (recompiled, not saved)" % sum(1 for s in srcs if s is None))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
