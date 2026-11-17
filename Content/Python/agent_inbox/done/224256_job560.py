import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump560.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    near = unreal.load_asset('/Game/Levels/PersistentLevel_HLODLayer_Instanced')
    far = unreal.load_asset('/Game/Levels/PersistentLevel_HLODLayer_Merged')
    near.modify()
    near.set_editor_property('layer_type', unreal.HLODLayerType.MESH_MERGE)
    s = near.get_editor_property('hlod_builder_settings')
    log("near layer type=%s settings class=%s" % (near.get_editor_property('layer_type'), s.get_class().get_name()))
    if s.get_class().get_name() != 'HLODBuilderMeshMergeSettings':
        raise RuntimeError("builder settings did not switch to mesh merge")
    s.modify()
    mm = s.get_editor_property('mesh_merge_settings')
    mm.set_editor_property('merge_materials', False)
    mm.set_editor_property('merge_equivalent_materials', True)
    # nearer layer: use the full-detail LOD the far layer does not
    try: mm.set_editor_property('lod_selection_type', unreal.MeshLODSelectionType.ALL_LO_DS)
    except Exception: pass
    s.set_editor_property('mesh_merge_settings', mm)
    mm = s.get_editor_property('mesh_merge_settings')
    log("near merge: merge_materials=%s equivalent=%s lod=%s" % (mm.get_editor_property('merge_materials'), mm.get_editor_property('merge_equivalent_materials'), mm.get_editor_property('lod_selection_type')))
    for l in (near, far):
        log("%s: type=%s cell=%s range=%s spatial=%s parent=%s" % (l.get_name(), l.get_editor_property('layer_type'), l.get_editor_property('cell_size'), l.get_editor_property('loading_range'), l.get_editor_property('is_spatially_loaded'), (l.get_editor_property('parent_layer').get_name() if l.get_editor_property('parent_layer') else None)))
    log("(not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
