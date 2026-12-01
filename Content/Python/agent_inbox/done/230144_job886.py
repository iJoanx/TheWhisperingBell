import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump886.txt"
L = []
try:
    dst = unreal.load_asset("/Game/Houses/Meshes/SM_Towers_Towers_119")
    md = dst.get_static_mesh_description(0)
    for i in range(md.get_vertex_instance_count()):
        md.set_vertex_instance_uv(unreal.VertexInstanceID(i), unreal.Vector2D(50.0, 0.9262000322341919), 5)
    dst.modify()
    dst.build_from_static_mesh_descriptions([md])
    chk = dst.get_static_mesh_description(0)
    L.append("tower UV5 restored %s" % {(chk.get_vertex_instance_uv(unreal.VertexInstanceID(i), 5).x, chk.get_vertex_instance_uv(unreal.VertexInstanceID(i), 5).y) for i in range(chk.get_vertex_instance_count())})
    # how the material reads the UVs
    mat = unreal.load_asset("/Game/Houses/MI_Houses_Master").get_base_material()
    L.append("base material %s" % mat.get_path_name())
    mel = unreal.MaterialEditingLibrary
    for e in mel.get_material_expressions(mat) if hasattr(mel, "get_material_expressions") else []:
        cn = e.get_class().get_name()
        if cn in ("MaterialExpressionTextureCoordinate", "MaterialExpressionCustom", "MaterialExpressionMaterialFunctionCall", "MaterialExpressionComment"):
            info = ""
            if cn == "MaterialExpressionTextureCoordinate":
                info = "index %d" % e.get_editor_property("coordinate_index")
            elif cn == "MaterialExpressionCustom":
                info = (e.get_editor_property("description") + " :: " + e.get_editor_property("code")[:1500])
            elif cn == "MaterialExpressionComment":
                info = e.get_editor_property("text")
            else:
                f = e.get_editor_property("material_function")
                info = f.get_path_name() if f else ""
            L.append("%s %s" % (cn, info))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
