import unreal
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
    if str(cust.get_editor_property('code')) != open(D + "code373.hlsl").read(): raise Exception("pixel code changed since my last edit - not touching it")
    ins = [str(i.get_editor_property('input_name')) for i in cust.get_editor_property('inputs')]
    srcs = dict(zip(ins, MEL.get_inputs_for_material_expression(m, cust)))
    def vs_of(vi): return MEL.get_inputs_for_material_expression(m, vi)[0]
    # VTintW / VTintR: new packed vertex code
    for n in ('VTintW', 'VTintR'):
        vs_of(srcs[n]).set_editor_property('code', open(D + "vs375.hlsl").read())
    # VMisc: float2 now, own short code (only needs UV2 / UV5)
    vm = vs_of(srcs['VMisc'])
    vm.set_editor_property('code', open(D + "vs375b.hlsl").read())
    vm.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT2)
    # VFace chain is no longer needed
    vi_face = srcs['VFace']; vs_face = vs_of(vi_face)
    w = MEL.get_inputs_for_material_expression(m, vs_face)[-1]
    cust.set_editor_property('inputs', [ci for ci in cust.get_editor_property('inputs') if str(ci.get_editor_property('input_name')) != 'VFace'])
    for e in (vi_face, vs_face, w):
        MEL.delete_material_expression(m, e)
    cust.set_editor_property('code', open(D + "code375.hlsl").read())
    MEL.recompile_material(m)
    st = MEL.get_statistics(m)
    out.append("ps %s (was 396), vs %s (was 200), interpolator scalars %s (was 16), uv scalars %s" % (st.get_editor_property('num_pixel_shader_instructions'),
               st.get_editor_property('num_vertex_shader_instructions'), st.get_editor_property('num_interpolator_scalars'), st.get_editor_property('num_uv_scalars')))
    out.append("recompiled (not saved)")
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump375.txt", "w").write("\n".join(out))
