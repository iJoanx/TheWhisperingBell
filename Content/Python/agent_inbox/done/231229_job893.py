import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump893.txt"
L = []
try:
    mat = unreal.load_asset("/Game/Houses/M_Houses_Master")
    for e in unreal.MaterialEditingLibrary.get_material_expressions(mat):
        if e.get_class().get_name() == "MaterialExpressionCustom" and e.get_editor_property("description") == "HouseTiles":
            L.append("INPUTS %s" % [i.get_editor_property("input_name") for i in e.get_editor_property("inputs")])
            L.append(e.get_editor_property("code"))
    mi = unreal.load_asset("/Game/Houses/MI_Houses_Master")
    for p in unreal.MaterialEditingLibrary.get_scalar_parameter_names(mat):
        L.append("scalar %s = %s" % (p, unreal.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(mi, p)))
    for p in unreal.MaterialEditingLibrary.get_texture_parameter_names(mat):
        t = unreal.MaterialEditingLibrary.get_material_instance_texture_parameter_value(mi, p)
        L.append("texture %s = %s" % (p, t.get_path_name() if t else None))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
