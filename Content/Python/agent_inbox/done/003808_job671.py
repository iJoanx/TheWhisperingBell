import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
try:
    lib = unreal.MaterialEditingLibrary
    mat = unreal.load_asset("/Game/Houses/M_Houses_Master")
    mp = mat.get_path_name()
    want = ("WindowPairing", "HideWindows")
    ch = []
    for e in unreal.ObjectIterator(unreal.MaterialExpressionStaticSwitchParameter):
        try:
            if e.get_outer() is None or e.get_outer().get_path_name() != mp:
                continue
        except Exception:
            continue
        nm = str(e.get_editor_property("parameter_name"))
        old = e.get_editor_property("default_value")
        out.append("switch %s default = %s" % (nm, old))
        if nm in want and not old:
            e.set_editor_property("default_value", True)
            ch.append(nm)
    out.append("master switches turned on: %s" % ch)
    if ch:
        lib.recompile_material(mat)
    mi = unreal.load_asset("/Game/Houses/MI_Houses_Master")
    for nm in want:
        try:
            out.append("MI %s before = %s" % (nm, lib.get_material_instance_static_switch_parameter_value(mi, nm)))
            lib.set_material_instance_static_switch_parameter_value(mi, nm, True)
            out.append("MI %s now = %s" % (nm, lib.get_material_instance_static_switch_parameter_value(mi, nm)))
        except Exception as ex:
            out.append("MI %s: %s" % (nm, ex))
    lib.update_material_instance(mi)
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump671.txt", "w").write("\n".join(out) + "\ndone\n")
