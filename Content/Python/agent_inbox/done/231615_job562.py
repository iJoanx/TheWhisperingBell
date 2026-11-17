import unreal
from collections import Counter
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump562.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    shapes = Counter(); examples = {}
    houses = Counter()
    for a in acts:
        if a.get_class().get_name() != 'StaticMeshActor': continue
        sm = a.static_mesh_component.get_editor_property('static_mesh')
        if not sm: continue
        lods = sms.get_lod_count(sm)
        uvs = tuple(sms.get_num_uv_channels(sm, l) for l in range(lods))
        key = (lods, uvs)
        if 'tower' in sm.get_name().lower():
            shapes[key] += 1; examples.setdefault(key, sm.get_name())
        elif str(a.get_folder_path()).startswith('Houses'):
            houses[key] += 1; examples.setdefault(('h',) + key, sm.get_name())
    log("towers (LOD count, UV channels per LOD): %s" % [(k, n, examples[k]) for k, n in shapes.most_common()])
    log("houses: %s" % [(k, n, examples[('h',) + k]) for k, n in houses.most_common(8)])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
