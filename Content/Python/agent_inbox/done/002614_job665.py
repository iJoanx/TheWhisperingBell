import unreal, os
out = []
mel = unreal.MaterialEditingLibrary
m = unreal.load_asset("/Game/Houses/M_Houses_Master") if unreal.EditorAssetLibrary.does_asset_exist("/Game/Houses/M_Houses_Master") else None
ar = unreal.AssetRegistryHelpers.get_asset_registry()
if m is None:
    for a in ar.get_assets_by_class(unreal.TopLevelAssetPath("/Script/Engine", "Material")):
        if str(a.asset_name) == "M_Houses_Master":
            m = a.get_asset(); break
out.append("master: %s" % (m.get_path_name() if m else None))
names = ["WindowPairing", "GreenChance", "RedChance", "Night", "HideWindows", "GreenStripWidth"]
for n in names:
    try:
        out.append("  master %s = %s" % (n, mel.get_material_default_scalar_parameter_value(m, n)))
    except Exception as e:
        out.append("  master %s ? %s" % (n, e))
for a in ar.get_assets_by_class(unreal.TopLevelAssetPath("/Script/Engine", "MaterialInstanceConstant")):
    mi = a.get_asset()
    try:
        par = mi.get_editor_property("parent")
    except Exception:
        continue
    root = par
    while root is not None and isinstance(root, unreal.MaterialInstance):
        root = root.get_editor_property("parent")
    if root is None or m is None or root.get_path_name() != m.get_path_name():
        continue
    vals = []
    for pv in mi.get_editor_property("scalar_parameter_values"):
        vals.append("%s=%s" % (pv.parameter_info.name, pv.parameter_value))
    out.append("MI %s: %s" % (mi.get_path_name(), ", ".join(vals)))
open(os.path.join(os.path.dirname(__file__), "dump665.txt"), "w").write("\n".join(out) + "\ndone\n")
