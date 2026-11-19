import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump611.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ws = world.get_world_settings(); wp = ws.get_editor_property('world_partition')
    k = 'runtime_cells_transformer_stack'
    v = list(wp.get_editor_property(k))
    for i, x in enumerate(v):
        try: log("  [%d] %s" % (i, x.to_dict()))
        except Exception as e: log("  [%d] %s (%s)" % (i, x, e))
    keep = [x for x in v if 'fastgeo' not in str(x.to_dict()).lower()]
    log("entries: %d -> keep %d" % (len(v), len(keep)))
    if len(keep) != len(v):
        wp.modify(); ws.modify()
        wp.set_editor_property(k, keep)
        log("now: %s" % [x.to_dict() for x in wp.get_editor_property(k)])
        try: log("level dirty: %s" % world.get_outermost().is_dirty())
        except Exception: pass
    log("(not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
