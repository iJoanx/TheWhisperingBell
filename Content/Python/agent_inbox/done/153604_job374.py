import unreal, re
out = []
MEL = unreal.MaterialEditingLibrary
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
try:
    m = unreal.load_asset('/Game/Houses/M_Houses_Master')
    seen, stack, cust = set(), [MEL.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR)], None
    while stack:
        e = stack.pop()
        if e is None or e.get_path_name() in seen: continue
        seen.add(e.get_path_name())
        if e.get_class().get_name() == 'MaterialExpressionCustom' and 'VTintW' in str(e.get_editor_property('code')): cust = e; break
        stack += list(MEL.get_inputs_for_material_expression(m, e))
    code = re.sub(r'//.*', '', str(cust.get_editor_property('code')))
    st = MEL.get_statistics(m)
    out.append("before: ps %s, uv scalars %s, interp %s" % (st.get_editor_property('num_pixel_shader_instructions'), st.get_editor_property('num_uv_scalars'), st.get_editor_property('num_interpolator_scalars')))
    keep, dropped = [], []
    for ci in cust.get_editor_property('inputs'):
        n = str(ci.get_editor_property('input_name'))
        if re.search(r'(?<![A-Za-z_0-9])' + n + r'(?![A-Za-z_0-9])', code): keep.append(ci)
        else: dropped.append(n)
    cust.set_editor_property('inputs', keep)
    out.append("pixel custom: dropped unused inputs %s" % dropped)
    MEL.recompile_material(m)
    st = MEL.get_statistics(m)
    out.append("after: ps %s, vs %s, uv scalars %s, interp %s" % (st.get_editor_property('num_pixel_shader_instructions'), st.get_editor_property('num_vertex_shader_instructions'),
               st.get_editor_property('num_uv_scalars'), st.get_editor_property('num_interpolator_scalars')))
    out.append("inputs now: %s" % [str(i.get_editor_property('input_name')) for i in cust.get_editor_property('inputs')])
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump374.txt", "w").write("\n".join(out))
