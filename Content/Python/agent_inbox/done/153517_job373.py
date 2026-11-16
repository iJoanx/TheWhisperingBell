import unreal
out = []
MEL = unreal.MaterialEditingLibrary
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
def dump(): open(D + "dump373.txt", "w").write("\n".join(out))
try:
    m = unreal.load_asset('/Game/Houses/M_Houses_Master')
    seen, stack, cust = set(), [MEL.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR)], None
    while stack:
        e = stack.pop()
        if e is None or e.get_path_name() in seen: continue
        seen.add(e.get_path_name())
        if e.get_class().get_name() == 'MaterialExpressionCustom': cust = e; break
        stack += list(MEL.get_inputs_for_material_expression(m, e))
    old = str(cust.get_editor_property('code'))
    if old != open(D + "code372.hlsl").read(): raise Exception("the material's code changed since my last edit - not touching it")
    open(D + "houses_custom_backup373.hlsl", "w").write(old)
    ins = [str(i.get_editor_property('input_name')) for i in cust.get_editor_property('inputs')]
    srcs = dict(zip(ins, MEL.get_inputs_for_material_expression(m, cust)))
    X, Y = cust.get_editor_property('material_expression_editor_x'), cust.get_editor_property('material_expression_editor_y')
    vs_code = open(D + "vs373.hlsl").read()
    pin_names = ['VTintW', 'VTintR', 'VFace', 'VMisc']
    # new PS inputs
    cins = list(cust.get_editor_property('inputs'))
    for n in pin_names:
        if n not in ins:
            ci = unreal.CustomInput(); ci.set_editor_property('input_name', n); cins.append(ci)
    cust.set_editor_property('inputs', cins)
    for k, pn in enumerate(pin_names):
        y = Y - 1200 + k * 300
        vs = MEL.create_material_expression(m, unreal.MaterialExpressionCustom, X - 1100, y)
        vs.set_editor_property('description', 'Houses VS ' + pn)
        vs.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT4)
        vs.set_editor_property('code', vs_code)
        names = ['UV1', 'UV2', 'UV5', 'Pal', 'SetsPerWard', 'NumWards', 'ColourStride', 'MaskStride', 'Which']
        vins = []
        for n in names:
            ci = unreal.CustomInput(); ci.set_editor_property('input_name', n); vins.append(ci)
        vs.set_editor_property('inputs', vins)
        for n in names[:-1]:
            if not MEL.connect_material_expressions(srcs[n], '', vs, n): out.append("connect %s failed" % n)
        w = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, X - 1300, y + 200)
        w.set_editor_property('r', float(k))
        MEL.connect_material_expressions(w, '', vs, 'Which')
        vi = MEL.create_material_expression(m, unreal.MaterialExpressionVertexInterpolator, X - 500, y)
        a = MEL.connect_material_expressions(vs, '', vi, 'VS')
        b = MEL.connect_material_expressions(vi, '', cust, pn)
        out.append("%s: VS custom -> interpolator %s, -> pixel custom %s" % (pn, a, b))
    cust.set_editor_property('code', open(D + "code373.hlsl").read())
    MEL.recompile_material(m)
    st = MEL.get_statistics(m)
    out.append("pixel shader instructions now: %s (was 407), vertex %s (was 166), interpolators %s" % (
        st.get_editor_property('num_pixel_shader_instructions'), st.get_editor_property('num_vertex_shader_instructions'), st.get_editor_property('num_interpolator_scalars')))
    out.append("recompiled (not saved)")
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
dump(); print("ok")
