import unreal
from collections import Counter
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump577.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    tw = Counter(); ground = []
    for a in acts:
        if isinstance(a, unreal.WorldPartitionHLOD): continue
        lbl = a.get_actor_label(); cls = a.get_class().get_name()
        rc = a.root_component
        mob = rc.get_editor_property('mobility') if rc else None
        sp = a.get_editor_property('is_spatially_loaded')
        tags = [str(t) for t in a.tags]
        mesh = ''
        smc = a.get_component_by_class(unreal.StaticMeshComponent)
        if smc and smc.static_mesh: mesh = smc.static_mesh.get_name()
        nsmc = len(a.get_components_by_class(unreal.StaticMeshComponent))
        if 'tower' in (lbl + mesh).lower():
            comp_mobs = tuple(sorted(set(str(c.get_editor_property('mobility')) for c in a.get_components_by_class(unreal.SceneComponent))))
            tw[(cls, str(mob), sp, comp_mobs, tuple(tags), nsmc, a.get_editor_property('replicates'))] += 1
        if not sp and cls == 'StaticMeshActor':
            ground.append((lbl, mesh, str(a.get_folder_path())))
    log("towers (class, root mobility, spatial, component mobilities, tags, #SMC, replicates):")
    for k, v in tw.most_common(): log("  %4d %s" % (v, k))
    log("\nnon-spatial StaticMeshActors outside Sewers:")
    for g in ground:
        if not g[2].startswith('Sewers'): log("  %s" % (g,))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
