import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump466.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    mel = unreal.MaterialEditingLibrary
    N = unreal.PropertyAccessChangeNotifyMode.ALWAYS
    # 1) foam: pixel grid + stepped opacity, tighter body band
    mat = unreal.load_asset('/Game/Water/M_WaterFoam')
    ex = [e for e in unreal.ObjectIterator(unreal.MaterialExpression) if e.get_outer() == mat]
    cu = [e for e in ex if isinstance(e, unreal.MaterialExpressionCustom)][0]
    params = {str(e.get_editor_property('parameter_name')): e for e in ex if isinstance(e, unreal.MaterialExpressionScalarParameter)}
    names = [str(i.get_editor_property('input_name')) for i in cu.get_editor_property('inputs')]
    src = dict(zip(names, mel.get_inputs_for_material_expression(mat, cu)))
    code = cu.get_editor_property('code')
    if 'Wq' not in code:
        code = "// pixel look: snap the foam to a world-space grid\nfloat3 Wq = W;\nWq.xy = (floor(W.xy / max(PixelSize, 0.1)) + 0.5) * max(PixelSize, 0.1);\n" + code
        code = code.replace("float2 rel = (W.xy - O.xy) / R;", "float2 rel = (Wq.xy - O.xy) / R;")
        code = code.replace("float2 p = W.xy / max(NoiseScale, 1.0)", "float2 p = Wq.xy / max(NoiseScale, 1.0)")
        code = code.replace("p = W.xy / max(NoiseScale * 0.45, 1.0)", "p = Wq.xy / max(NoiseScale * 0.45, 1.0)")
        code = code.replace("float3 pr = W - O;", "float3 pr = Wq - O;")
        old = "return saturate(max(max(foam, hug) * graze, contactLine)) * Amount;"
        assert old in code, "graze line missing (job465 not applied?)"
        code = code.replace(old, """float a = saturate(max(max(foam, hug) * graze, contactLine));
a = Steps > 0.5 ? floor(a * Steps + 0.5) / Steps : a;   // hard opacity steps
return a * Amount;""")
        cu.set_editor_property('code', code)
        for n, v, y in (('PixelSize', 5.0, 1500), ('Steps', 3.0, 1565)):
            e = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, -1400, y)
            e.set_editor_property('parameter_name', n); e.set_editor_property('default_value', v); e.set_editor_property('group', 'Foam')
            names.append(n); src[n] = e
        ins = []
        for n in names:
            ci = unreal.CustomInput(); ci.set_editor_property('input_name', n); ins.append(ci)
        cu.set_editor_property('inputs', ins)
        for n in names:
            if src.get(n) is None or not mel.connect_material_expressions(src[n], '', cu, n): log("connect fail " + n)
    for n, v in (('BodyBand', 12.0), ('FoamOuter', 0.75), ('NoiseScale', 35.0)):
        if n in params: params[n].set_editor_property('default_value', v)
    mel.recompile_material(mat)
    log("foam: pixel grid 5 cm, 3 opacity steps, body band 12 cm; unconnected %d" % sum(1 for s in mel.get_inputs_for_material_expression(mat, cu) if s is None))
    # 2) smaller foam radius on both characters
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); lib = unreal.SubobjectDataBlueprintFunctionLibrary
    for gp, r in (('/Game/ThirdPerson/Blueprints/CBP_PC_Hope', 70.0), ('/Game/ThirdPerson/Blueprints/CBP_PC_GolKosh', 90.0)):
        bp = unreal.load_asset(gp)
        for hd in sub.k2_gather_subobject_data_for_blueprint(bp):
            o = lib.get_object(lib.get_data(hd))
            if isinstance(o, unreal.TWBWaterFoamComponent):
                o.modify(); o.set_editor_property('foam_radius', r)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        log("%s foam radius %s" % (gp.split('/')[-1], r))
    # 3) swim stroke speeds further apart
    for bsp in ('/Game/Characters/Hope/Animations/BS_Hope_Swim', '/Game/Characters/Golkosh/Animations/BS_GK_Swim'):
        bs = unreal.load_asset(bsp); bs.modify()
        sd = list(bs.get_editor_property('sample_data'))
        rates = {1.0: 0.65, 2.0: 1.1, 3.0: 1.7}
        for s in sd:
            x = s.get_editor_property('sample_value').x
            if x in rates: s.set_editor_property('rate_scale', rates[x])
        bs.set_editor_property('sample_data', sd, N)
        log("%s rates: %s" % (bsp.split('/')[-1], [(s.get_editor_property('sample_value').x, round(s.get_editor_property('rate_scale'), 2)) for s in bs.get_editor_property('sample_data')]))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
