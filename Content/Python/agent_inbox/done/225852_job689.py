import unreal
from collections import Counter
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump689.txt"
L = []
try:
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = sub.get_all_level_actors()
    blocks = [a for a in acts if a.get_actor_label().startswith("SM_Houses_Block")]
    hl = [a for a in acts if a.get_class().get_name() == "WorldPartitionHLOD"]
    L.append("SM_Houses_Block actors loaded: %d" % len(blocks))
    L.append("WorldPartitionHLOD actors loaded: %d" % len(hl))
    c = Counter()
    for a in acts:
        if isinstance(a, unreal.StaticMeshActor) and not a.actor_has_tag("HouseExport"):
            lab = a.get_actor_label()
            c[lab.rstrip("0123456789_")] += 1
    L.append("other static mesh actors by label: %s" % c.most_common(30))
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    n = 0
    for a in ar.get_assets(unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "StaticMesh")],
                                           package_paths=["/Game"], recursive_paths=True)):
        if str(a.asset_name).startswith("SM_Houses_Block"):
            n += 1
    L.append("SM_Houses_Block mesh assets: %d" % n)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
