import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
OLD = "float winTile = ((isWall > 0.5 && hid < 0.5 && (slotI < 0.5 || (slotI > 1.5 && slotI < 3.5))) || abs(slotI - 10.0) < 0.5) ? 1.0 : 0.0;"
NEW = "float winTile = ((isWall > 0.5 && hid < 0.5 && (slotI < 0.5 || (slotI > 1.5 && slotI < 3.5) || slotI > 14.5)) || abs(slotI - 10.0) < 0.5) ? 1.0 : 0.0;   // + TopSpecial1 / 2 (15, 16): their windows follow the same mask rules, so a 255 window half on a special lights with its partner"
OLD2 = "// not where the window is hidden or half hidden. Every tile rolls for itself, so a column can get none, one or several. Never glows."
NEW2 = "// not where the window is hidden or half hidden. Every tile rolls for itself, so a column can get none, one or several. Its windows light like any window."
try:
    lib = unreal.MaterialEditingLibrary
    mat = unreal.load_asset("/Game/Houses/M_Houses_Master")
    mp = mat.get_path_name()
    hit = 0
    for e in unreal.ObjectIterator(unreal.MaterialExpressionCustom):
        try:
            if e.get_outer() is None or e.get_outer().get_path_name() != mp:
                continue
        except Exception:
            continue
        code = e.get_editor_property("code")
        if OLD in code:
            open(D + "zz_houses_tiles_before_specialglow.hlsl", "w", encoding="utf-8").write(code)
            code = code.replace(OLD, NEW).replace(OLD2, NEW2)
            e.set_editor_property("code", code)
            hit += 1
    out.append("patched: %d" % hit)
    if hit:
        lib.recompile_material(mat)
        out.append("recompiled")
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump674.txt", "w").write("\n".join(out) + "\ndone\n")
