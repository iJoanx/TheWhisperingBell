import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump464.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    log("level: " + unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name())
    n = 0
    for a in eas.get_all_level_actors():
        if isinstance(a, unreal.PostProcessVolume):
            s = a.get_editor_property('settings'); wbs = s.get_editor_property('weighted_blendables')
            arr = list(wbs.get_editor_property('array'))
            keep = [wb for wb in arr if wb.get_editor_property('object') and 'Dither' not in wb.get_editor_property('object').get_name()]
            removed = [wb.get_editor_property('object').get_name() for wb in arr if wb not in keep and wb.get_editor_property('object')]
            wbs.set_editor_property('array', keep); s.set_editor_property('weighted_blendables', wbs); a.set_editor_property('settings', s)
            log("%s: removed %s, kept %s" % (a.get_actor_label(), removed, [wb.get_editor_property('object').get_name() for wb in keep])); n += 1
    log("post-process volumes changed: %d (not saved)" % n)
except Exception:
    import traceback; log(traceback.format_exc()[-1200:])
print("ok")
