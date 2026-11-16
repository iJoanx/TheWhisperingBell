import unreal
out = []
def dump():
    open(r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump367.txt", "w").write("\n".join(out))
MEL = unreal.MaterialEditingLibrary
try:
    m = unreal.load_asset('/Game/Houses/M_Houses_Master')
    seen, stack, cust = set(), [MEL.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR)], None
    while stack:
        e = stack.pop()
        if e is None or e.get_path_name() in seen: continue
        seen.add(e.get_path_name())
        if e.get_class().get_name() == 'MaterialExpressionCustom': cust = e; break
        stack += list(MEL.get_inputs_for_material_expression(m, e))
    code = str(cust.get_editor_property('code'))
    open(r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\houses_custom_backup367.hlsl", "w").write(code)
    W_OLD = "float winTile = (isWall > 0.5 && hid < 0.5 && (slotI < 0.5 || (slotI > 1.5 && slotI < 3.5))) ? 1.0 : 0.0;   // BottomFloor / TopFloor / TopFloorNarrow"
    W_NEW = "float winTile = ((isWall > 0.5 && hid < 0.5 && (slotI < 0.5 || (slotI > 1.5 && slotI < 3.5))) || abs(slotI - 10.0) < 0.5) ? 1.0 : 0.0;   // BottomFloor / TopFloor / TopFloorNarrow / GableFlat (its 255 window sits on the apex, shared by both mirrored halves)"
    if code.count(W_OLD) != 1: raise Exception("winTile line not found once")
    code = code.replace(W_OLD, W_NEW)
    cust.set_editor_property('code', code)
    MEL.recompile_material(m)
    c2 = str(cust.get_editor_property('code'))
    out.append("gable windows in: %s" % ('GableFlat (its 255' in c2))
    out.append("recompiled (not saved)")
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
dump(); print("ok")
