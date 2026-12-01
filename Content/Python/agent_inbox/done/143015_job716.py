import unreal
from collections import Counter, defaultdict
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump716.txt"
L = []
try:
    descs = unreal.WorldPartitionBlueprintLibrary.get_actor_descs()
    per = Counter(); cls_per = defaultdict(Counter); ex = defaultdict(list); spat = defaultdict(Counter)
    label_dl = {}
    for d in descs:
        dls = [str(x.export_text()).split(".")[-1].strip("\x27\"") for x in (d.get_editor_property("data_layer_assets") or [])]
        key = "+".join(sorted(dls)) if dls else "(none)"
        per[key] += 1
        cls = str(d.get_editor_property("native_class").get_name()) if d.get_editor_property("native_class") else "?"
        cls_per[key][cls] += 1
        spat[key][bool(d.get_editor_property("is_spatially_loaded"))] += 1
        if len(ex[key]) < 4:
            ex[key].append(str(d.get_editor_property("label")))
        label_dl[str(d.get_editor_property("label"))] = key
    for k, v in per.most_common():
        L.append("%s: %d  spatial=%s  classes=%s  e.g. %s" % (k, v, dict(spat[k]), cls_per[k].most_common(5), ex[k]))
    # tagged actors -> their data layers
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    tagdl = defaultdict(Counter)
    for a in sub.get_all_level_actors():
        for t in a.tags:
            t = str(t)
            if t.startswith("RDL_"):
                tagdl[t][label_dl.get(a.get_actor_label(), "?")] += 1
    for t, c in tagdl.items():
        L.append("tag %s -> %s" % (t, dict(c)))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
