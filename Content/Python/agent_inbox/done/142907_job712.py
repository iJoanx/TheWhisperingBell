import unreal
from collections import Counter, defaultdict
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump712.txt"
L = []
try:
    # every actor desc (loaded or not): its data layers
    lib = unreal.WorldPartitionBlueprintLibrary
    descs = lib.get_actor_descs()
    L.append("actor descs: %d" % len(descs))
    try:
        L.append("desc props sample: " + ", ".join(x for x in dir(descs[0]) if not x.startswith("_"))[:800])
    except Exception:
        pass
    # loaded actors: tags x data layers
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    dls = unreal.get_editor_subsystem(unreal.DataLayerEditorSubsystem)
    acts = sub.get_all_level_actors()
    L.append("loaded actors: %d" % len(acts))
    combo = Counter()
    tagcount = Counter()
    dlcount = Counter()
    examples = defaultdict(list)
    for a in acts:
        tags = [str(t) for t in a.tags if str(t).startswith(("RDL_", "EDL_", "DL_"))]
        try:
            layers = [d.get_data_layer_short_name() for d in dls.get_data_layer_instances(a)] if hasattr(dls, "get_data_layer_instances") else []
        except Exception:
            layers = []
        if not layers:
            try:
                layers = [x.get_data_layer_short_name() for x in a.get_data_layer_instances()]
            except Exception:
                pass
        for t in tags: tagcount[t] += 1
        for d in layers: dlcount[d] += 1
        if tags or any(("EDL" in d or "Sewer" in d) for d in layers):
            k = (tuple(sorted(tags)), tuple(sorted(layers)))
            combo[k] += 1
            if len(examples[k]) < 3:
                examples[k].append("%s(%s)" % (a.get_actor_label(), a.get_class().get_name()))
    L.append("tags: %s" % dict(tagcount))
    L.append("layers of loaded actors: %s" % dict(dlcount))
    for k, v in combo.most_common(60):
        L.append("  tags=%s layers=%s : %d  e.g. %s" % (list(k[0]), list(k[1]), v, examples[k]))
    # which data layers are loaded in editor right now
    for d in dls.get_all_data_layers():
        try:
            L.append("DL %s loaded_in_editor=%s visible=%s" % (d.get_data_layer_short_name(), d.is_loaded_in_editor(), d.is_visible()))
        except Exception as e:
            L.append("DL %s ? %s" % (d.get_name(), e))
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w").write("\n".join(str(x) for x in L))
