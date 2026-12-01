import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump694.txt"
BAK = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\code694_HouseTiles_before.hlsl"
ANCHOR = "if (hidP > 0.5 && (slotI < 0.5 || (slotI > 1.5 && slotI < 3.5))"
PATCH = ("// narrow walls (TopFloorNarrow) keep their windows: a neighbour in front does not empty them\n"
         "if (abs(slotI - 3.0) < 0.5) { hid = 0.0; hidP = 0.0; }\n")
OLD = ("// narrow walls (TopFloorNarrow) keep their windows: a neighbour in front does not empty them\n"
       "if (abs(slotI - 3.0) < 0.5) { hid = 0.0; hidP = 0.0; }\n")
NEW = ("// narrow walls (TopFloorNarrow): no half-window strip next to a hidden tile (it eats their windows);\n"
       "// a narrow tile that is itself hidden still turns empty below\n"
       "if (abs(slotI - 3.0) < 0.5) { hidP = 0.0; }\n")
L = []
try:
    mat = unreal.load_asset("/Game/Houses/M_Houses_Master")
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(mat)
    node = None
    for e in unreal.ObjectIterator(unreal.MaterialExpressionCustom):
        if mat.get_path_name() in e.get_path_name() and e.get_editor_property("description") == "HouseTiles":
            node = e
    code = node.get_editor_property("code")
    open(BAK, "w").write(code)
    if code.count(OLD) == 1:
        code = code.replace(OLD, NEW)
    elif "{ hidP = 0.0; }" in code:
        L.append("already in the new form")
    else:
        code = code.replace(ANCHOR, NEW + ANCHOR)
    node.set_editor_property("code", code)
    unreal.MaterialEditingLibrary.recompile_material(mat)
    L.append("narrow: strip off, full occlusion kept; recompiled")
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(L))
