import unreal, re
from collections import Counter
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump578.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    acts = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.WorldPartitionHLOD)
    c = Counter()
    for a in acts:
        lbl = a.get_actor_label()
        lay = 'Merged' if 'Merged' in lbl else 'Instanced'
        dl = 'DL' if re.search(r'_d[0-9A-F]+$', lbl) else 'noDL'
        for comp in a.get_components_by_class(unreal.StaticMeshComponent):
            keys = []
            for k in ('visible', 'hidden_in_game', 'is_editor_only'):
                try: keys.append((k, comp.get_editor_property(k)))
                except Exception: keys.append((k, '?'))
            try: keys.append(('coll', str(comp.get_collision_enabled())))
            except Exception: pass
            keys.append(('mesh', bool(comp.static_mesh)))
            c[(lay, dl, a.get_editor_property('is_spatially_loaded'), tuple(keys))] += 1
    for k, v in sorted(c.items()): log("%4d %s" % (v, k))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
