import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump710.txt"
L = []
try:
    pkg = "/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry"
    L.append("dirty: %s" % unreal.EditorAssetLibrary.is_asset_dirty(pkg) if hasattr(unreal.EditorAssetLibrary, "is_asset_dirty") else "no is_asset_dirty")
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
    L.append("in dirty content list: %s" % (pkg in dirty))
    L.append("dirty packages total: %d" % len(dirty))
    n = [n for n in unreal.ObjectIterator(unreal.EdGraphNode) if n.get_path_name().endswith("BP_WB_Sewer_Entry:ApplySewerView.K2Node_CallFunction_62")][0]
    for p in n.list_all_pins():
        L.append("  %s = %s connected=%d" % (p.get_pin_name(), p.get_pin_value(), len(p.list_connected_pins())))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
