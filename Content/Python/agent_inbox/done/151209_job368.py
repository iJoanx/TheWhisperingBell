import unreal
out = []
def dump():
    open(r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump368.txt", "w").write("\n".join(out))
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
    open(r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\houses_custom_backup368.hlsl", "w").write(code)
    R = [
      ("float dbgRow = 0.0;\n", "float dbgRow = 0.0;\nfloat gDbg = 0.0;                                                  // the window level as decided (0, 1/8 .. 7/8, 1 = 255)\n"),
      ("    dbgCol = colK;\n    dbgRow = rowK;\n", "    dbgCol = colK;\n    dbgRow = rowK;\n    gDbg = gLvl / 8.0;\n"),
      ("//   2 = which windows are lit: red = red window lit, green = green window lit (yellow = both), dark = dark; outside windows = grey",
       "//   2 = which windows are lit: a lit window shows its own green level, a dark one is dark blue; outside windows = grey\n//   4 = window ids: each window in its green level as the shader reads it (red added = 255, the shared window); grey = not a window tile"),
      ("        col = (winTile > 0.5) ? float3(litR, litG, 0.0) : float3(0.15, 0.15, 0.15);",
       "        col = (winTile > 0.5 && gDbg > 0.01) ? ((litR + litG > 0.5) ? float3(0.0, gDbg, 0.0) : float3(0.05, 0.05, 0.12)) : float3(0.15, 0.15, 0.15);"),
      ("    else\n        col = float3(fmod(floor(fl + 0.5), 2.0), fmod(floor(v + 0.001), 2.0), fr);",
       "    else if (DebugView < 3.5)\n        col = float3(fmod(floor(fl + 0.5), 2.0), fmod(floor(v + 0.001), 2.0), fr);\n    else\n        col = (winTile > 0.5) ? float3(gDbg > 0.99 ? 1.0 : 0.0, gDbg, 0.0) : float3(0.15, 0.15, 0.15);"),
    ]
    for a, b in R:
        if code.count(a) != 1: raise Exception("expected one match for %r, found %d" % (a[:80], code.count(a)))
        code = code.replace(a, b)
    cust.set_editor_property('code', code)
    MEL.recompile_material(m)
    c2 = str(cust.get_editor_property('code'))
    out.append("debug views in: %s; gable windows still in: %s" % ('gDbg = gLvl / 8.0;' in c2, 'GableFlat (its 255' in c2))
    out.append("recompiled (not saved)")
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
dump(); print("ok")
