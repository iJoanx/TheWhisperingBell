import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump686.txt"
CODE = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\code686_"
L = []
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for name in ["HouseArray", "MaskArray"]:
        hits = [a for a in ar.get_assets(unreal.ARFilter(package_paths=["/Game"], recursive_paths=True)) if str(a.asset_name) == name]
        for h in hits:
            t = unreal.load_asset(str(h.package_name))
            srcs = t.get_editor_property("source_textures")
            L.append("%s %s slices=%d size=%sx%s srgb=%s" % (name, h.package_name, len(srcs), t.blueprint_get_size_x(),
                     t.blueprint_get_size_y(), t.get_editor_property("srgb")))
            for i in (0, 16, 17, 7 * 17, 28 * 17, 28 * 13, len(srcs) - 1):
                if i < len(srcs):
                    L.append("   [%d] %s" % (i, srcs[i].get_path_name() if srcs[i] else None))
    mi = None
    for a in ar.get_assets(unreal.ARFilter(package_paths=["/Game"], recursive_paths=True)):
        if str(a.asset_name) in ("MI_Houses_Master", "M_Houses_Master"):
            o = unreal.load_asset(str(a.package_name))
            L.append("== %s %s" % (a.package_name, o.get_class().get_name()))
            if isinstance(o, unreal.MaterialInstanceConstant):
                for p in o.get_editor_property("scalar_parameter_values"):
                    L.append("   scalar %s = %s" % (p.parameter_info.name, p.parameter_value))
                for p in o.get_editor_property("texture_parameter_values"):
                    L.append("   tex %s = %s" % (p.parameter_info.name, p.parameter_value.get_path_name() if p.parameter_value else None))
                L.append("   parent %s" % o.get_editor_property("parent").get_path_name())
                for nm in unreal.MaterialEditingLibrary.get_scalar_parameter_names(o):
                    L.append("   (all scalar) %s = %s" % (nm, unreal.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(o, nm)))
                for nm in unreal.MaterialEditingLibrary.get_texture_parameter_names(o):
                    v = unreal.MaterialEditingLibrary.get_material_instance_texture_parameter_value(o, nm)
                    L.append("   (all tex) %s = %s" % (nm, v.get_path_name() if v else None))
                for nm in unreal.MaterialEditingLibrary.get_static_switch_parameter_names(o):
                    L.append("   (switch) %s = %s" % (nm, unreal.MaterialEditingLibrary.get_material_instance_static_switch_parameter_value(o, nm)))
            else:
                mat = o
                for nm in unreal.MaterialEditingLibrary.get_scalar_parameter_names(mat):
                    L.append("   default scalar %s = %s" % (nm, unreal.MaterialEditingLibrary.get_material_default_scalar_parameter_value(mat, nm)))
                for nm in unreal.MaterialEditingLibrary.get_texture_parameter_names(mat):
                    v = unreal.MaterialEditingLibrary.get_material_default_texture_parameter_value(mat, nm)
                    L.append("   default tex %s = %s" % (nm, v.get_path_name() if v else None))
                k = 0
                for e in unreal.ObjectIterator(unreal.MaterialExpressionCustom):
                    if e.get_outer() == mat or mat.get_path_name() in e.get_path_name():
                        code = e.get_editor_property("code")
                        desc = e.get_editor_property("description")
                        ins = [i.get_editor_property("input_name") for i in e.get_editor_property("inputs")]
                        L.append("   custom %d '%s' inputs=%s lines=%d" % (k, desc, ins, code.count("\n") + 1))
                        open(CODE + "%d.hlsl" % k, "w").write("// %s\n// inputs %s\n%s" % (desc, ins, code))
                        k += 1
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
