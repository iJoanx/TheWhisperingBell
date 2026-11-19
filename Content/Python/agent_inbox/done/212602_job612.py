import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump612.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ws = world.get_world_settings(); wp = ws.get_editor_property('world_partition')
    v = list(wp.get_editor_property('runtime_cells_transformer_stack'))
    log("entries before: %d" % len(v))
    if len(v) == 1:
        wp.modify(); ws.modify()
        wp.set_editor_property('runtime_cells_transformer_stack', [])
        log("entries after: %d" % len(wp.get_editor_property('runtime_cells_transformer_stack')))
    log("(not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
