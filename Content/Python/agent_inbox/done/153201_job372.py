import unreal
out = []
MEL = unreal.MaterialEditingLibrary
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
def dump(): open(D + "dump372.txt", "w").write("\n".join(out))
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
    cur = open(D + "houses_custom_current371.hlsl").read()
    if old != cur: raise Exception("the material's code changed since I read it - not touching it")
    open(D + "houses_custom_backup372.hlsl", "w").write(old)
    cust.set_editor_property('code', open(D + "code372.hlsl").read())
    ins = [str(i.get_editor_property('input_name')) for i in cust.get_editor_property('inputs')]
    srcs = dict(zip(ins, MEL.get_inputs_for_material_expression(m, cust)))
    x0, y0 = cust.get_editor_property('material_expression_editor_x') - 700, cust.get_editor_property('material_expression_editor_y')
    def const(v, x, y):
        c = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, x, y); c.set_editor_property('r', float(v)); return c
    k = 0
    # settings that never change while playing -> static switches (the compiler then drops the unused paths)
    for name in ('HideWindows', 'WindowPairing', 'EdgeInset'):
        p = srcs.get(name)
        dv = p.get_editor_property('default_value') if p else 1.0
        if p: MEL.delete_material_expression(m, p)
        y = y0 + 1400 + k * 220; k += 1
        sw = MEL.create_material_expression(m, unreal.MaterialExpressionStaticSwitchParameter, x0, y)
        sw.set_editor_property('parameter_name', name)
        sw.set_editor_property('default_value', dv > 0.5)
        MEL.connect_material_expressions(const(1, x0 - 200, y), '', sw, 'True')
        MEL.connect_material_expressions(const(0, x0 - 200, y + 80), '', sw, 'False')
        out.append("%s -> static switch (default %s): %s" % (name, dv > 0.5, MEL.connect_material_expressions(sw, '', cust, name)))
    # the debug views: only compiled in when the DebugViews switch is on (e.g. in a debug material instance)
    p = srcs.get('DebugView')
    y = y0 + 1400 + k * 220
    sw = MEL.create_material_expression(m, unreal.MaterialExpressionStaticSwitchParameter, x0, y)
    sw.set_editor_property('parameter_name', 'DebugViews')
    sw.set_editor_property('default_value', False)
    MEL.connect_material_expressions(p, '', sw, 'True')
    MEL.connect_material_expressions(const(0, x0 - 200, y + 80), '', sw, 'False')
    out.append("DebugView behind DebugViews switch: %s" % MEL.connect_material_expressions(sw, '', cust, 'DebugView'))
    MEL.recompile_material(m)
    st = MEL.get_statistics(m)
    out.append("pixel shader instructions now: %s (was 448), vertex %s" % (st.get_editor_property('num_pixel_shader_instructions'), st.get_editor_property('num_vertex_shader_instructions')))
    out.append("recompiled (not saved)")
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
dump(); print("ok")
