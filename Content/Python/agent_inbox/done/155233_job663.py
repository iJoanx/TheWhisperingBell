import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump663.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    sm = unreal.load_asset("/Game/Level/Mount/WB_Mount")
    bs = unreal.EditorStaticMeshLibrary.get_lod_build_settings(sm, 0)
    bs.set_editor_property("distance_field_resolution_scale", 1.0)
    bs.set_editor_property("generate_distance_field_as_if_two_sided", False)
    unreal.EditorStaticMeshLibrary.set_lod_build_settings(sm, 0, bs)
    b2 = unreal.EditorStaticMeshLibrary.get_lod_build_settings(sm, 0)
    log("WB_Mount DF res scale %s, two-sided %s (nothing saved)" % (b2.get_editor_property("distance_field_resolution_scale"), b2.get_editor_property("generate_distance_field_as_if_two_sided")))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
