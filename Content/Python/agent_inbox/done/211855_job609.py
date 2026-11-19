import unreal
from collections import Counter
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump609.txt", "w", encoding="utf-8").write("\n".join(out))
TAGS = ('Water_Sea', 'Water_Sewage', 'Water_Underside')
try:
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    found = Counter(); tagged = 0; spatial = Counter()
    for a in acts:
        hit = set()
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            for t in TAGS:
                if c.component_has_tag(t): hit.add(t)
        if not hit: continue
        key = (a.get_class().get_name(), tuple(sorted(hit)), bool(a.get_editor_property('is_spatially_loaded')))
        found[key] += 1
        tags = list(a.tags)
        if 'CellTransformer_IgnoreActor' not in [str(t) for t in tags]:
            a.modify()
            tags.append(unreal.Name('CellTransformer_IgnoreActor'))
            a.tags = tags
            tagged += 1
    log("water actors (class, water tags, spatially loaded): count")
    for k, v in found.items(): log("  %s : %d" % (k, v))
    log("tagged CellTransformer_IgnoreActor on %d actors (not saved)" % tagged)
    log("note: only actors loaded in the editor were scanned: %d actors loaded" % len(acts))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
