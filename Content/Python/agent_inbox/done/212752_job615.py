import unreal
from collections import Counter
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump615.txt", "w", encoding="utf-8").write("\n".join(out))
TAG = 'CellTransformer_IgnoreActor'
try:
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    hit = Counter(); new = 0
    for a in acts:
        if isinstance(a, unreal.WorldPartitionHLOD): continue
        folder = str(a.get_folder_path())
        dls = []
        try: dls = [d.get_name() for d in a.get_editor_property('data_layer_assets') if d]
        except Exception: pass
        cls = a.get_class().get_name()
        is_sewer = folder.lower().startswith('sewer') or 'sewer' in cls.lower() or any('sewer' in d.lower() for d in dls) or '_Shaft' in a.get_actor_label()
        if not is_sewer: continue
        hit[(cls, folder.split('/')[0], tuple(dls))] += 1
        tags = list(a.tags)
        if TAG not in [str(t) for t in tags]:
            a.modify(); tags.append(unreal.Name(TAG)); a.tags = tags; new += 1
    for k, v in hit.most_common(): log("%5d %s" % (v, k))
    log("sewer actors found: %d, newly tagged: %d (not saved)" % (sum(hit.values()), new))
    log("BP_SewerNode loaded: %d (434 exist in total)" % sum(v for k, v in hit.items() if k[0] == 'BP_SewerNode_C'))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
