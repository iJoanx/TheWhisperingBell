import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump660.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    sm = unreal.load_asset("/Game/Level/Mount/WB_Mount")
    bs = unreal.EditorStaticMeshLibrary.get_lod_build_settings(sm, 0)
    log("WB_Mount: DF res scale %s, two-sided %s, cap %s" % (bs.get_editor_property("distance_field_resolution_scale"),
        bs.get_editor_property("generate_distance_field_as_if_two_sided"),
        unreal.SystemLibrary.get_console_variable_int_value("r.DistanceFields.MaxPerMeshResolution")))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
