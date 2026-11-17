import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump462.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    mel = unreal.MaterialEditingLibrary
    mat = unreal.load_asset('/Game/Water/M_WaterFoam')
    ex = [e for e in unreal.ObjectIterator(unreal.MaterialExpression) if e.get_outer() == mat]
    cu = [e for e in ex if isinstance(e, unreal.MaterialExpressionCustom)][0]
    names = [str(i.get_editor_property('input_name')) for i in cu.get_editor_property('inputs')]
    srcs = mel.get_inputs_for_material_expression(mat, cu)
    log("inputs %d, missing: %s" % (len(names), [n for n, s in zip(names, srcs) if s is None]))
    log("A0 source: %s" % [s.get_class().get_name() for n, s in zip(names, srcs) if n == 'A0'])
    log("has body code: %s" % ('TWB_SEGD' in cu.get_editor_property('code')))
    log("dirty/saved check: package dirty = %s" % mat.get_outermost().is_dirty() if hasattr(mat.get_outermost(), 'is_dirty') else "n/a")
    ok = unreal.MaterialEditingLibrary.recompile_material(mat)
    log("recompiled")
    log("current level: " + unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name())
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
