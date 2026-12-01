import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump698.txt"
BAK = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\code698_%s_before.hlsl"
REPL = [("512.0 * blk * MaskStride", "1024.0 * blk * MaskStride"),
        ("float mb = floor(pkS / 512.0);", "float mb = floor(pkS / 1024.0);"),
        ("float cb = pkS - mb * 512.0;", "float cb = pkS - mb * 1024.0;"),
        ("colour slice + 512 * mask slice", "colour slice + 1024 * mask slice"),
        ("first colour slice + 512 * first mask slice", "first colour slice + 1024 * first mask slice")]
L = []
try:
    mat = unreal.load_asset("/Game/Houses/M_Houses_Master")
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(mat)
    changed = 0
    for e in unreal.ObjectIterator(unreal.MaterialExpressionCustom):
        if mat.get_path_name() not in e.get_path_name():
            continue
        desc = e.get_editor_property("description")
        code = e.get_editor_property("code")
        new = code
        for a, b in REPL:
            new = new.replace(a, b)
        if new != code:
            open(BAK % desc.replace(" ", "_"), "w").write(code)
            e.set_editor_property("code", new)
            changed += 1
            L.append("patched '%s' (512 left: %d)" % (desc, new.count("512")))
        else:
            L.append("unchanged '%s'" % desc)
    if changed:
        unreal.MaterialEditingLibrary.recompile_material(mat)
        L.append("recompiled")
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(L))
