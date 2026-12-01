import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump887.txt"
L = []
try:
    src = unreal.load_asset("/Game/Houses/Meshes/SM_Houses_5998")
    ry = src.get_static_mesh_description(0).get_vertex_instance_uv(unreal.VertexInstanceID(0), 5).y
    dst = unreal.load_asset("/Game/Houses/Meshes/SM_Towers_Towers_119")
    md = dst.get_static_mesh_description(0)
    for i in range(md.get_vertex_instance_count()):
        u = md.get_vertex_instance_uv(unreal.VertexInstanceID(i), 5)
        md.set_vertex_instance_uv(unreal.VertexInstanceID(i), unreal.Vector2D(u.x, ry), 5)
    dst.modify()
    dst.build_from_static_mesh_descriptions([md])
    chk = dst.get_static_mesh_description(0)
    L.append("tower UV5 now %s" % {(chk.get_vertex_instance_uv(unreal.VertexInstanceID(i), 5).x, chk.get_vertex_instance_uv(unreal.VertexInstanceID(i), 5).y) for i in range(chk.get_vertex_instance_count())})
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
