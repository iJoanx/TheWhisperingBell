import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump563.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    near = unreal.load_asset('/Game/Levels/PersistentLevel_HLODLayer_Instanced')
    near.modify()
    near.set_editor_property('loading_range', 500000.0)     # 5 km: data-layer districts stay covered from anywhere
    s = near.get_editor_property('hlod_builder_settings'); s.modify()
    mm = s.get_editor_property('mesh_merge_settings')
    mm.set_editor_property('lod_selection_type', unreal.MeshLODSelectionType.SPECIFIC_LOD)
    mm.set_editor_property('specific_lod', 0)
    s.set_editor_property('mesh_merge_settings', mm)
    mm = s.get_editor_property('mesh_merge_settings')
    log("near: range=%s lod=%s specific=%s merge_materials=%s" % (near.get_editor_property('loading_range'), mm.get_editor_property('lod_selection_type'), mm.get_editor_property('specific_lod'), mm.get_editor_property('merge_materials')))
    unreal.EditorAssetLibrary.save_loaded_asset(near) if False else None
    log("(not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
