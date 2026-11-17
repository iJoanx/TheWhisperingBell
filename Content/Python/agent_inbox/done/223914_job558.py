import unreal
from collections import Counter
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump558.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    # 1) merged layer: merge meshes, keep original materials (sections sharing a material are combined)
    l = unreal.load_asset('/Game/Levels/PersistentLevel_HLODLayer_Merged')
    s = l.get_editor_property('hlod_builder_settings'); mm = s.get_editor_property('mesh_merge_settings')
    l.modify(); s.modify()
    mm.set_editor_property('merge_materials', False)
    mm.set_editor_property('merge_equivalent_materials', True)
    s.set_editor_property('mesh_merge_settings', mm)
    mm = s.get_editor_property('mesh_merge_settings')
    log("Merged layer: merge_materials=%s merge_equivalent_materials=%s" % (mm.get_editor_property('merge_materials'), mm.get_editor_property('merge_equivalent_materials')))
    # 2) sewers: leave them out of HLODs
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    changed = Counter()
    for a in acts:
        if str(a.get_folder_path()).split('/')[0] != 'Sewers': continue
        if a.get_editor_property('enable_auto_lod_generation'):
            a.modify(); a.set_editor_property('enable_auto_lod_generation', False)
            changed[a.get_class().get_name()] += 1
    left = sum(1 for a in acts if str(a.get_folder_path()).split('/')[0] == 'Sewers' and a.get_editor_property('enable_auto_lod_generation'))
    log("Sewers excluded from HLOD: %s ; still included: %d (not saved)" % (dict(changed), left))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
