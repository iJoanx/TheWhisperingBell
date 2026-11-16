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
    code = str(cust.get_editor_property('code'))
    open(D + "houses_custom_backup377.hlsl", "w").write(code)
    A = "if (abs(slotI - 13.0) < 0.5 && Nrm.z < -0.5)\n    qS = float2(0.5 / 64.0, 63.5 / 64.0);"
    B = """// the FACE's own direction (from the screen-space change of the position), so smooth-shaded normals can't blur the edge;
// flipped to the side of the shading normal so its sign is right
float3 fN = normalize(cross(ddx(WPos), ddy(WPos)));
fN = (dot(fN, Nrm) < 0.0) ? -fN : fN;
if (abs(slotI - 13.0) < 0.5 && fN.z < -0.5)
    qS = float2(0.5 / 64.0, 63.5 / 64.0);"""
    if code.count(A) != 1: raise Exception("eave line not found once")
    code = code.replace(A, B)
    ins = list(cust.get_editor_property('inputs'))
    if 'WPos' not in [str(i.get_editor_property('input_name')) for i in ins]:
        ci = unreal.CustomInput(); ci.set_editor_property('input_name', 'WPos'); ins.append(ci)
        cust.set_editor_property('inputs', ins)
    cust.set_editor_property('code', code)
    wp = MEL.create_material_expression(m, unreal.MaterialExpressionWorldPosition, cust.get_editor_property('material_expression_editor_x') - 400, cust.get_editor_property('material_expression_editor_y') + 1150)
    try: wp.set_editor_property('world_position_shader_offset', unreal.WorldPositionIncludedOffsets.WPT_CAMERA_RELATIVE)
    except Exception as e: out.append("camera-relative option: " + str(e)[:120])
    out.append("WPos connected: %s" % MEL.connect_material_expressions(wp, '', cust, 'WPos'))
    MEL.recompile_material(m)
    st = MEL.get_statistics(m)
    out.append("ps %s, vs %s" % (st.get_editor_property('num_pixel_shader_instructions'), st.get_editor_property('num_vertex_shader_instructions')))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump377.txt", "w").write("\n".join(out))
