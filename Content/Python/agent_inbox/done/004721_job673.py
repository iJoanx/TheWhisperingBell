import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
OLD = "    float keyG = (WindowPairing > 0.5) ? floor(colK * 0.5) : colK;"
NEW = ("    // the 255 window straddles the seam between two neighbouring tiles. Key it on THAT seam, whichever edge of the tile it is on:\n"
       "    // a pixel in the right half of its tile belongs to the seam at u = col + 1, one in the left half to the seam at u = col.\n"
       "    // Both halves of the window get the same key, so they always light together (no matter which tile of a pair is mirrored).\n"
       "    float keyG = (WindowPairing > 0.5) ? (colK + ((fr > 0.5) ? 1.0 : 0.0)) : colK;")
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
            open(D + "zz_houses_tiles_before_seamkey.hlsl", "w", encoding="utf-8").write(code)
            e.set_editor_property("code", code.replace(OLD, NEW))
            hit += 1
            out.append("patched custom node: %s" % e.get_editor_property("description"))
    out.append("patched: %d" % hit)
    if hit:
        lib.recompile_material(mat)
        out.append("recompiled")
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump673.txt", "w").write("\n".join(out) + "\ndone\n")
