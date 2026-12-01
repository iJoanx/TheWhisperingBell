import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
try:
    lib = unreal.MaterialEditingLibrary
    mat = unreal.load_asset("/Game/Houses/M_Houses_Master")
    aes = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
    open_eds = [a.get_path_name() for a in aes.get_all_edited_assets()] if hasattr(aes, "get_all_edited_assets") else []
    if any("M_Houses_Master" in p for p in open_eds):
        out.append("ABORT: the material editor for M_Houses_Master is open")
    else:
        want = {"WindowPairing": 1.0, "HideWindows": 1.0}
        done = []
        # walk all expressions reachable from the outputs and the custom node inputs
        seen = {}; stack = []
        for p in ("MP_BASE_COLOR", "MP_EMISSIVE_COLOR", "MP_ROUGHNESS", "MP_NORMAL", "MP_SPECULAR", "MP_METALLIC", "MP_OPACITY_MASK"):
            n = lib.get_material_property_input_node(mat, getattr(unreal.MaterialProperty, p))
            if n: stack.append(n)
        while stack:
            e = stack.pop()
            if e.get_name() in seen: continue
            seen[e.get_name()] = e
            stack += [x for x in lib.get_inputs_for_material_expression(mat, e) if x]
        for e in seen.values():
            if isinstance(e, unreal.MaterialExpressionScalarParameter):
                nm = str(e.get_editor_property("parameter_name"))
                if nm in want:
                    old = e.get_editor_property("default_value")
                    e.set_editor_property("default_value", want[nm])
                    done.append("%s %s -> %s" % (nm, old, want[nm]))
        out.append("changed: " + "; ".join(done))
        if done:
            lib.recompile_material(mat)
            for nm in want:
                out.append("  now %s = %s" % (nm, lib.get_material_default_scalar_parameter_value(mat, nm)))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump667.txt", "w").write("\n".join(out) + "\ndone\n")
