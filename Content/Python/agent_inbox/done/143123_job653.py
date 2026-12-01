import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump653.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    sm = unreal.load_asset("/Game/Level/Mount/WB_Mount")
    bs = unreal.EditorStaticMeshLibrary.get_lod_build_settings(sm, 0)
    bs.set_editor_property("generate_distance_field_as_if_two_sided", False)
    bs.set_editor_property("distance_field_resolution_scale", 16.0)
    unreal.EditorStaticMeshLibrary.set_lod_build_settings(sm, 0, bs)      # rebuilds the mesh and its distance field
    b2 = unreal.EditorStaticMeshLibrary.get_lod_build_settings(sm, 0)
    log("two-sided DF = %s, DF res scale = %s, full precision UVs = %s" % (
        b2.get_editor_property("generate_distance_field_as_if_two_sided"),
        b2.get_editor_property("distance_field_resolution_scale"),
        b2.get_editor_property("use_full_precision_u_vs")))
    log("done (nothing saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
