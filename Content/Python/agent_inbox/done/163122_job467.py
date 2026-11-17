import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump467.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    mel = unreal.MaterialEditingLibrary
    mat = unreal.load_asset('/Game/Water/M_WaterFoam')
    ex = [e for e in unreal.ObjectIterator(unreal.MaterialExpression) if e.get_outer() == mat]
    cu = [e for e in ex if isinstance(e, unreal.MaterialExpressionCustom)][0]
    names = [str(i.get_editor_property('input_name')) for i in cu.get_editor_property('inputs')]
    srcs = mel.get_inputs_for_material_expression(mat, cu)
    log("inputs: " + ", ".join("%s<-%s" % (n, s.get_class().get_name().replace('MaterialExpression', '') if s else 'NONE') for n, s in zip(names, srcs)))
    # reconnect W explicitly to be sure
    wp = [e for e in ex if isinstance(e, unreal.MaterialExpressionWorldPosition)]
    if wp:
        log("W reconnect: %s" % mel.connect_material_expressions(wp[0], '', cu, 'W'))
    mel.recompile_material(mat); log("recompiled")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
