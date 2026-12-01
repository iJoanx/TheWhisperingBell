import unreal
from collections import Counter
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump695.txt"
L = []
try:
    for name in ["HouseArray", "MaskArray"]:
        arr = unreal.load_asset("/Game/Houses/" + name)
        srcs = arr.get_editor_property("source_textures")
        L.append("%s: %d slices" % (name, len(srcs)))
        per = {}
        for i, t in enumerate(srcs):
            if not t:
                L.append("  slice %d EMPTY" % i); continue
            folder = t.get_path_name().split("/")[-2]
            sz = (t.blueprint_get_size_x(), t.blueprint_get_size_y())
            src = t.get_editor_property("asset_import_data").get_first_filename()
            per.setdefault(folder, Counter())[(sz, t.get_editor_property("srgb"))] += 1
            if "Field" in folder and name == "HouseArray" and i % 17 in (13, 14):
                L.append("  [%d] %s %s src=%s" % (i, t.get_name(), sz, src))
        for f, c in per.items():
            L.append("  %s %s" % (f, dict(c)))
    # tower / house meshes: UV channels + precision, Field (other chat) vs the current export
    ses = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for p in ["/Game/Houses/Meshes/SM_Towers_Field_00", "/Game/Houses/Meshes/SM_Towers_Field_01",
              "/Game/Houses/Meshes/SM_Towers_Towers_00", "/Game/Houses/Meshes/SM_Houses_Field_00",
              "/Game/Houses/Meshes/SM_Houses_0000", "/Game/Houses/Meshes/SM_Houses_Irregular_00"]:
        if not unreal.EditorAssetLibrary.does_asset_exist(p):
            L.append("%s missing" % p); continue
        sm = unreal.load_asset(p)
        bs = ses.get_lod_build_settings(sm, 0)
        L.append("%s uvch=%d fullprec=%s mat=%s" % (p.split("/")[-1], ses.get_num_uv_channels(sm, 0),
                 bs.get_editor_property("use_full_precision_u_vs"), sm.get_material(0).get_name() if sm.get_material(0) else None))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
