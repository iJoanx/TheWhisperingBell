import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
try:
    lib = unreal.MaterialEditingLibrary
    mi = unreal.load_asset("/Game/Houses/MI_Houses_Master")
    for nm in ("WindowPairing", "HideWindows"):
        lib.set_material_instance_scalar_parameter_value(mi, nm, 1.0)
    lib.update_material_instance(mi)
    for nm in ("WindowPairing", "HideWindows", "RoofUVScale"):
        out.append("%s = %s" % (nm, lib.get_material_instance_scalar_parameter_value(mi, nm)))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump668.txt", "w").write("\n".join(out) + "\ndone\n")
