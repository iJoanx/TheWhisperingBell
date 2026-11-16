import unreal
out = []
def dump():
    open(r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump362.txt", "w").write("\n".join(out))
MEL = unreal.MaterialEditingLibrary
try:
    m = unreal.load_asset('/Game/Houses/M_Houses_Master')
    seen, stack, cust = set(), [MEL.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR)], None
    while stack:
        e = stack.pop()
        if e is None or e.get_path_name() in seen: continue
        seen.add(e.get_path_name())
        if e.get_class().get_name() == 'MaterialExpressionCustom': cust = e; break
        stack += list(MEL.get_inputs_for_material_expression(m, e))
    code = str(cust.get_editor_property('code'))
    open(r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\houses_custom_backup362.hlsl", "w").write(code)
    A_OLD = "col = lerp(col, ovl, saturate(amt * TintStrength * hasWard));"
    A_NEW = """col = lerp(col, ovl, saturate(amt * TintStrength * hasWard));
// roof gable: the mask's RED marks the parts that take the ROOF tint (the palette's roof row of this ward)
if (abs(slotI - 10.0) < 0.5)
{
    float pvRoof = (wi * 2.0 + 1.0 + 0.5) / (NumWards * 2.0);
    float3 tintRoof = Pal.SampleLevel(PalSampler, float2(saturate(Rand), pvRoof), 0).rgb;
    float3 ovlRoof = lerp(2.0 * col * tintRoof, 1.0 - 2.0 * (1.0 - col) * (1.0 - tintRoof), step(0.5, col));
    col = lerp(col, ovlRoof, saturate(amtRaw.r * TintStrength * hasWard));
}"""
    for o in (A_OLD,):
        if code.count(o) != 1: raise Exception("expected one match for %r, found %d" % (o, code.count(o)))
    code = code.replace(A_OLD, A_NEW)
    cust.set_editor_property('code', code)
    MEL.recompile_material(m)
    c2 = str(cust.get_editor_property('code'))
    out.append("gable roof tint in: %s" % ('pvRoof' in c2))
    out.append("recompiled (not saved)")
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
dump(); print("ok")
