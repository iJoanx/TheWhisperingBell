import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump460.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    mel = unreal.MaterialEditingLibrary
    mat = unreal.load_asset('/Game/Water/M_WaterFoam')
    ex = [e for e in unreal.ObjectIterator(unreal.MaterialExpression) if e.get_outer() == mat]
    cu = [e for e in ex if isinstance(e, unreal.MaterialExpressionCustom)][0]
    names = [str(i.get_editor_property('input_name')) for i in cu.get_editor_property('inputs')]
    cur = dict(zip(names, mel.get_inputs_for_material_expression(mat, cu)))
    log("missing inputs before: " + str([n for n in names if cur.get(n) is None]))
    params = {str(e.get_editor_property('parameter_name')): e for e in ex if isinstance(e, (unreal.MaterialExpressionScalarParameter, unreal.MaterialExpressionVectorParameter))}
    # world position
    if cur.get('W') is None:
        wp = [e for e in ex if isinstance(e, unreal.MaterialExpressionWorldPosition)]
        wp = wp[0] if wp else mel.create_material_expression(mat, unreal.MaterialExpressionWorldPosition, -1400, -300)
        log("W connect: %s" % mel.connect_material_expressions(wp, '', cu, 'W'))
    # capsule A params need all 4 components (xyz + radius): append RGB + A
    for i in range(8):
        p = params['FoamSegA%d' % i]
        ap = [e for e in ex if isinstance(e, unreal.MaterialExpressionAppendVector) and e.get_editor_property('desc') == 'SegA%d' % i]
        if ap: ap = ap[0]
        else:
            ap = mel.create_material_expression(mat, unreal.MaterialExpressionAppendVector, p.get_editor_property('material_expression_editor_x') + 220, p.get_editor_property('material_expression_editor_y'))
            ap.set_editor_property('desc', 'SegA%d' % i)
            ok1 = mel.connect_material_expressions(p, '', ap, 'A')
            ok2 = mel.connect_material_expressions(p, 'A', ap, 'B')
            if not (ok1 and ok2): log("append wiring failed for A%d (%s %s)" % (i, ok1, ok2))
        if not mel.connect_material_expressions(ap, '', cu, 'A%d' % i): log("connect fail A%d" % i)
    # anything else still unconnected?
    cur = dict(zip(names, mel.get_inputs_for_material_expression(mat, cu)))
    log("missing inputs after: " + str([n for n in names if cur.get(n) is None]))
    mel.recompile_material(mat); log("recompiled (not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
