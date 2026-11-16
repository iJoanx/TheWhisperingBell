import unreal
out = []
def dump():
    open(r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump363.txt", "w").write("\n".join(out))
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
    open(r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\houses_custom_backup363.hlsl", "w").write(code)
    A_OLD = code[code.index("    float3 pR = frac("):code.index("    glow = saturate(max(litR, litG));")]
    A_NEW = """    // Which window: the GREEN level of the mask (read at the texel centre, so a filtered edge can never give an in-between level).
    //   255             = the window split across the seam of a tile pair: both halves share ONE decision (keyG, the pair)
    //   32, 64, ... 224 = a window inside this tile: each level is its own window with its own decision
    //   0               = no window
    float gPt = MaskArr.SampleLevel(MaskArrSampler, float3((floor(saturate(qS) * 64.0) + 0.5) / 64.0, mb + slotI), 0).g;
    float gLvl = floor(gPt * 255.0 / 32.0 + 0.5);                  // 0 none, 1..7 single windows, 8 = 255 = the shared window
    float isShared = gLvl > 7.5 ? 1.0 : 0.0;
    float isSingle = (gLvl > 0.5 && gLvl < 7.5) ? 1.0 : 0.0;
    float keyW = (isShared > 0.5) ? keyG : (colK * 8.0 + gLvl);
    float seed = (isShared > 0.5) ? 517.0 : 1301.0;
    float3 pW = frac(float3(Rq + seed, keyW + 3.0 * rowK + 211.0, wallK + 89.0) * float3(0.1031, 0.1030, 0.0973));
    pW += dot(pW, pW.yxz + 33.33);
    float hW = frac((pW.x + pW.y) * pW.z);
    litG = isShared * step(hW, GreenChance);                       // GreenChance: how often the shared (seam) windows are lit
    litR = isSingle * step(hW, RedChance);                         // RedChance:   how often the single windows are lit
    dbgCol = colK;
    dbgRow = rowK;
"""
    for o in (A_OLD,):
        if code.count(o) != 1: raise Exception("expected one match for %r, found %d" % (o, code.count(o)))
    code = code.replace(A_OLD, A_NEW)
    cust.set_editor_property('code', code)
    MEL.recompile_material(m)
    c2 = str(cust.get_editor_property('code'))
    out.append("window levels in: %s" % ('gLvl' in c2))
    out.append("recompiled (not saved)")
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
dump(); print("ok")
