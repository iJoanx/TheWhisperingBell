import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump573.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    n = 0; skipped = 0; lod_on = 0
    with unreal.ScopedEditorTransaction("Sewer nodes spatially loaded") as t:
        for a in acts:
            if a.get_class().get_name() != 'BP_SewerNode_C': continue
            if a.get_editor_property('is_spatially_loaded'): skipped += 1; continue
            a.modify()
            a.set_editor_property('is_spatially_loaded', True)
            n += 1
            try:
                if a.get_editor_property('enable_auto_lod_generation'): lod_on += 1
            except Exception: pass
    log("BP_SewerNode_C set spatially loaded: %d (already: %d); with HLOD generation still on: %d (not saved)" % (n, skipped, lod_on))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
