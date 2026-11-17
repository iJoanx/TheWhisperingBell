import unreal
from collections import Counter, defaultdict
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump572.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    nonsp = Counter(); folders = defaultdict(Counter); grids = Counter(); total = 0
    pawns = []
    for a in acts:
        if isinstance(a, unreal.WorldPartitionHLOD): continue
        total += 1
        try: sp = a.get_editor_property('is_spatially_loaded')
        except Exception: sp = '?'
        try: g = str(a.get_editor_property('runtime_grid'))
        except Exception: g = '?'
        grids[g] += 1
        cls = a.get_class().get_name()
        if isinstance(a, (unreal.Pawn,)) or 'NPC' in cls.upper():
            pawns.append((cls, sp, str(a.get_folder_path())))
        if sp is False:
            nonsp[cls] += 1
            folders[str(a.get_folder_path()).split('/')[0]][cls] += 1
    log("loaded actors (excluding HLOD): %d, NOT spatially loaded: %d" % (total, sum(nonsp.values())))
    log("runtime grids: %s" % dict(grids))
    log("\nNOT spatially loaded by class:")
    for k, v in nonsp.most_common(40): log("  %4d %s" % (v, k))
    log("\nNOT spatially loaded by top folder:")
    for f, c in sorted(folders.items(), key=lambda x: -sum(x[1].values()))[:30]:
        log("  %4d %s  %s" % (sum(c.values()), f or '(none)', dict(c.most_common(5))))
    pc = Counter((c, s, f.split('/')[0]) for c, s, f in pawns)
    log("\npawns / NPC-like placed actors (class, spatially_loaded, top folder):")
    for k, v in pc.most_common(30): log("  %4d %s" % (v, k))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
