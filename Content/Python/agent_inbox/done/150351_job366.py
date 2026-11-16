import unreal
out = []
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
    checks = {
        'special-tile rounding': 'float p2 = floor(pk + 0.5) - oneTile * 100000.0;',
        'half-window strip (A1)': 'float hidP = 0.0;',
        'strip snapped to whole pixels': 'floor(saturate(qm.x) * 64.0) >= 64.0 - floor(GreenStripWidth * 64.0 + 0.5)',
        'ground floor = whole tile (B)': '(ground > 0.5 || floor(saturate(qm.x)',
        'roof undersides = one texel': 'qS = float2(0.5 / 64.0, 63.5 / 64.0);',
        'gable red = roof tint': 'float pvRoof',
        'window ids from green levels': 'float gLvl = floor(gPt * 255.0 / 32.0 + 0.5);',
        'gable windows light': 'abs(slotI - 10.0) < 0.5) ? 1.0 : 0.0;',
    }
    for k, v in checks.items(): out.append("%-32s %s" % (k, "OK" if v in code else "MISSING"))
    ins = [str(i.get_editor_property('input_name')) for i in cust.get_editor_property('inputs')]
    out.append("inputs GreenStripWidth: %s, Nrm: %s" % ('GreenStripWidth' in ins, 'Nrm' in ins))
    try: out.append("GreenStripWidth default = %s" % MEL.get_material_default_scalar_parameter_value(m, 'GreenStripWidth'))
    except Exception as e: out.append("param err " + str(e)[:100])
    i = code.find("float winTile")
    out.append("winTile line now: " + code[i:code.find(chr(10), i)])
    try: out.append("unsaved changes: %s" % (m.get_path_name().split('.')[0] in [str(p.get_name()) for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]))
    except Exception as e: out.append("dirty check err " + str(e)[:120])
    out.append("on-disk package: %s" % unreal.EditorAssetLibrary.does_asset_exist('/Game/Houses/M_Houses_Master'))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1200:])
open(r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump366.txt", "w").write("\n".join(out))
