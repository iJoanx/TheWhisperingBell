import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump709.txt"
L = []
try:
    L.append("BlueprintGraphPinLibrary: " + ", ".join(x for x in dir(unreal.BlueprintGraphPinLibrary) if not x.startswith("_")))
    n = [n for n in unreal.ObjectIterator(unreal.EdGraphNode) if n.get_path_name().startswith("/Game/Level/WhisperingBell/Blueprints/BP_WB_Sewer_Entry.") and "62" in n.get_name()][0]
    pins = n.list_all_pins()
    p = pins[0]
    L.append("pin type: %s" % type(p))
    L.append("pin dir: " + ", ".join(x for x in dir(p) if not x.startswith("_")))
    for p in pins:
        L.append("  %s dir=%s type=%s" % (p.get_pin_name(), p.get_pin_direction(), p.get_pin_type_display_string()))
    for fn in dir(unreal.BlueprintGraphPinLibrary):
        if fn.startswith("get") or "default" in fn.lower() or "link" in fn.lower():
            try:
                L.append("  try %s(pin) -> %s" % (fn, getattr(unreal.BlueprintGraphPinLibrary, fn)(pins[2])))
            except Exception as e:
                L.append("  try %s: %s" % (fn, str(e)[:150]))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
