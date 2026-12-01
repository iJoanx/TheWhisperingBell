import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump885.txt"
L = []
try:
    src = unreal.load_asset("/Game/Houses/Meshes/SM_Houses_5998")
    dst = unreal.load_asset("/Game/Houses/Meshes/SM_Towers_Towers_119")
    smd = src.get_static_mesh_description(0)
    suv = smd.get_vertex_instance_uv(unreal.VertexInstanceID(0), 5)
    L.append("house UV5 exact %r %r" % (suv.x, suv.y))
    md = dst.get_static_mesh_description(0)
    old = md.get_vertex_instance_uv(unreal.VertexInstanceID(0), 5)
    L.append("tower UV5 old exact %r %r  (backup)" % (old.x, old.y))
    n = md.get_vertex_instance_count()
    for i in range(n):
        md.set_vertex_instance_uv(unreal.VertexInstanceID(i), unreal.Vector2D(suv.x, suv.y), 5)
    dst.modify()
    dst.build_from_static_mesh_descriptions([md])
    chk = dst.get_static_mesh_description(0)
    vals = set()
    for i in range(chk.get_vertex_instance_count()):
        u = chk.get_vertex_instance_uv(unreal.VertexInstanceID(i), 5)
        vals.add((u.x, u.y))
    L.append("tower UV5 now %s  verts %d  uv channels %d" % (vals, chk.get_vertex_instance_count(), unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).get_num_uv_channels(dst, 0)))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
