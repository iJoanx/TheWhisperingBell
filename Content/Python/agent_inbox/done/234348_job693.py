import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump693.txt"
BAK = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\code693_HouseTiles_before.hlsl"
ANCHOR = "if (hidP > 0.5 && (slotI < 0.5 || (slotI > 1.5 && slotI < 3.5))"
PATCH = ("// narrow walls (TopFloorNarrow) keep their windows: a neighbour in front does not empty them\n"
         "if (abs(slotI - 3.0) < 0.5) { hid = 0.0; hidP = 0.0; }\n")
L = []
try:
    mat = unreal.load_asset("/Game/Houses/M_Houses_Master")
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(mat)
    node = None
    for e in unreal.ObjectIterator(unreal.MaterialExpressionCustom):
        if mat.get_path_name() in e.get_path_name() and e.get_editor_property("description") == "HouseTiles":
            node = e
    if not node:
        raise RuntimeError("HouseTiles node not found")
    code = node.get_editor_property("code")
    open(BAK, "w").write(code)
    if "abs(slotI - 3.0) < 0.5) { hid = 0.0" in code:
        L.append("already patched")
    elif code.count(ANCHOR) != 1:
        raise RuntimeError("anchor found %d times" % code.count(ANCHOR))
    else:
        code = code.replace(ANCHOR, PATCH + ANCHOR)
        node.set_editor_property("code", code)
        unreal.MaterialEditingLibrary.recompile_material(mat)
        L.append("patched + recompiled; backup of the old code: " + BAK)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(L))
