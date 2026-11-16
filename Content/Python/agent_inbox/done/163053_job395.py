import unreal
out = []
def dump():
    open(r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump395.txt", "w").write("\n".join(out))
MEL = unreal.MaterialEditingLibrary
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
    open(r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\houses_custom_backup395.hlsl", "w").write(code)
    R = [
      ("        col = (winTile > 0.5) ? float3(gDbg > 0.99 ? 1.0 : 0.0, gDbg, 0.0) : float3(0.15, 0.15, 0.15);",
       """    {
        // one colour per window level: 32 red, 64 orange, 96 blue, 128 magenta, 160 cyan, 192 white, 224 purple, 255 yellow (shared)
        float L = floor(gDbg * 8.0 + 0.5);
        float3 c = float3(0.0, 0.0, 0.0);
        if      (L == 1.0) c = float3(1.0, 0.0, 0.0);
        else if (L == 2.0) c = float3(1.0, 0.5, 0.0);
        else if (L == 3.0) c = float3(0.0, 0.3, 1.0);
        else if (L == 4.0) c = float3(1.0, 0.0, 1.0);
        else if (L == 5.0) c = float3(0.0, 1.0, 1.0);
        else if (L == 6.0) c = float3(1.0, 1.0, 1.0);
        else if (L == 7.0) c = float3(0.5, 0.0, 1.0);
        else if (L == 8.0) c = float3(1.0, 1.0, 0.0);
        col = (winTile > 0.5) ? c : float3(0.15, 0.15, 0.15);
    }"""),
      ("//   4 = window ids: each window in its green level as the shader reads it (red added = 255, the shared window); grey = not a window tile",
       "//   4 = window ids: each green level its own colour (32 red, 64 orange, 96 blue, 128 magenta, 160 cyan, 192 white, 224 purple, 255 yellow); grey = not a window tile"),
    ]
    for a, b in R:
        if code.count(a) != 1: raise Exception("expected one match for %r, found %d" % (a[:80], code.count(a)))
        code = code.replace(a, b)
    cust.set_editor_property('code', code)
    MEL.recompile_material(m)
    c2 = str(cust.get_editor_property('code'))
    out.append("debug 4 colours in: %s" % ('L == 8.0' in c2))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
dump(); print("ok")
