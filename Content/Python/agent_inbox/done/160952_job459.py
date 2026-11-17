import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump459.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    mel = unreal.MaterialEditingLibrary
    mat = unreal.load_asset('/Game/Water/M_WaterFoam')
    ex = [e for e in unreal.ObjectIterator(unreal.MaterialExpression) if e.get_outer() == mat]
    cu = [e for e in ex if isinstance(e, unreal.MaterialExpressionCustom)][0]
    params = {str(e.get_editor_property('parameter_name')): e for e in ex if isinstance(e, (unreal.MaterialExpressionScalarParameter, unreal.MaterialExpressionVectorParameter))}
    # existing input wiring (keep it)
    old_names = [str(i.get_editor_property('input_name')) for i in cu.get_editor_property('inputs')]
    old_src = dict(zip(old_names, mel.get_inputs_for_material_expression(mat, cu)))
    def vp(name, x, y, val):
        if name in params: return params[name]
        e = mel.create_material_expression(mat, unreal.MaterialExpressionVectorParameter, x, y)
        e.set_editor_property('parameter_name', name); e.set_editor_property('group', 'Driven by component'); e.set_editor_property('default_value', val)
        params[name] = e; return e
    def sp(name, v, x, y):
        if name in params: params[name].set_editor_property('default_value', v); return params[name]
        e = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, x, y)
        e.set_editor_property('parameter_name', name); e.set_editor_property('default_value', v); e.set_editor_property('group', 'Foam')
        params[name] = e; return e
    seg_src = {}
    for i in range(8):
        seg_src['A%d' % i] = vp('FoamSegA%d' % i, -1900, -300 + i * 140, unreal.LinearColor(0, 0, 0, -1))
        seg_src['B%d' % i] = vp('FoamSegB%d' % i, -1900, -230 + i * 140, unreal.LinearColor(0, 0, 0, 0))
    new_sc = {'BodyBand': sp('BodyBand', 22.0, -1400, 1300), 'BodyStrength': sp('BodyStrength', 1.0, -1400, 1365)}
    sp('FoamStrength', 0.35, 0, 0)  # the round halo is now a faint outer layer
    code = cu.get_editor_property('code')
    marker = "// contact line where this plane cuts the body"
    assert marker in code
    body = r'''// foam hugging the body: distance (cm) from this pixel to the nearest physics capsule near the water
float3 pr = W - O;
float bd = 1e6;
#define TWB_SEGD(a, b) ((a).w < 0 ? 1e6 : length(pr - ((a).xyz + ((b).xyz - (a).xyz) * saturate(dot(pr - (a).xyz, (b).xyz - (a).xyz) / max(dot((b).xyz - (a).xyz, (b).xyz - (a).xyz), 1e-4)))) - (a).w)
bd = min(bd, TWB_SEGD(A0, B0)); bd = min(bd, TWB_SEGD(A1, B1)); bd = min(bd, TWB_SEGD(A2, B2)); bd = min(bd, TWB_SEGD(A3, B3));
bd = min(bd, TWB_SEGD(A4, B4)); bd = min(bd, TWB_SEGD(A5, B5)); bd = min(bd, TWB_SEGD(A6, B6)); bd = min(bd, TWB_SEGD(A7, B7));
#undef TWB_SEGD
float bandW = max(BodyBand * (0.55 + 0.9 * n), 1.0);
float bodyFoam = bd < 1e5 ? 1.0 - smoothstep(0.0, bandW, bd) : 0.0;
bodyFoam = smoothstep(0.0, max(Softness, 0.001), saturate(bodyFoam * (0.6 + 0.8 * n) - Clump * 0.4)) * BodyStrength;
foam = max(foam, bodyFoam);
'''
    if 'TWB_SEGD' not in code:
        code = code.replace(marker, body + marker)
    cu.set_editor_property('code', code)
    names = old_names + [n for n in ['A%d' % i for i in range(8)] + ['B%d' % i for i in range(8)] + ['BodyBand', 'BodyStrength'] if n not in old_names]
    ins = []
    for n in names:
        ci = unreal.CustomInput(); ci.set_editor_property('input_name', n); ins.append(ci)
    cu.set_editor_property('inputs', ins)
    src = dict(old_src); src.update(seg_src); src.update(new_sc)
    for n in names:
        if src.get(n) is None or not mel.connect_material_expressions(src[n], '', cu, n): log("connect fail " + n)
    mel.recompile_material(mat); log("M_WaterFoam: body-hugging foam added (%d inputs), recompiled (not saved)" % len(names))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
