import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
try:
    mat = unreal.load_asset("/Game/Houses/M_Houses_Master")
    mp = mat.get_path_name()
    for cls in (unreal.MaterialExpressionScalarParameter, unreal.MaterialExpressionConstant, unreal.MaterialExpressionCollectionParameter, unreal.MaterialExpressionStaticSwitchParameter):
        for e in unreal.ObjectIterator(cls):
            try:
                if e.get_outer() is None or e.get_outer().get_path_name() != mp:
                    continue
            except Exception:
                continue
            if cls is unreal.MaterialExpressionScalarParameter:
                out.append("P %s = %s  (%s)" % (e.get_editor_property("parameter_name"), e.get_editor_property("default_value"), e.get_name()))
            elif cls is unreal.MaterialExpressionConstant:
                out.append("C %s = %s" % (e.get_name(), e.get_editor_property("r")))
            elif cls is unreal.MaterialExpressionCollectionParameter:
                out.append("MPC %s %s" % (e.get_editor_property("parameter_name"), e.get_name()))
            else:
                out.append("SS %s" % e.get_editor_property("parameter_name"))
    for e in unreal.ObjectIterator(unreal.MaterialExpressionCustom):
        try:
            if e.get_outer() is None or e.get_outer().get_path_name() != mp:
                continue
        except Exception:
            continue
        ins = e.get_editor_property("inputs")
        row = []
        for ci in ins:
            nm = str(ci.get_editor_property("input_name"))
            src = ci.get_editor_property("input")
            ex = src.get_editor_property("expression") if src else None
            lab = ex.get_name() if ex else "-"
            if ex and isinstance(ex, unreal.MaterialExpressionScalarParameter):
                lab += "[" + str(ex.get_editor_property("parameter_name")) + "]"
            row.append("%s<-%s" % (nm, lab))
        out.append("CUSTOM %s: %s" % (e.get_editor_property("description"), ", ".join(row)))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump670.txt", "w").write("\n".join(out) + "\ndone\n")
