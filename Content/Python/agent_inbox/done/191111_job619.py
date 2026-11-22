import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump619.txt", "w", encoding="utf-8").write("\n".join(out))
PAIRS = {'BP_WB_SW9': 'SL_405_Shaft', 'BP_WB_SW15': 'SL_423_Shaft', 'BP_WB_SW13': 'SL_428_Shaft', 'BP_WB_SW16': 'SL_420_Shaft', 'BP_WB_SW14': 'SL_023_Shaft'}
try:
    EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    by = {a.get_actor_label(): a for a in EAS.get_all_level_actors() if a.get_actor_label() in set(PAIRS) | set(PAIRS.values())}
    for m, s in PAIRS.items():
        a = by.get(m); sh = by.get(s)
        if not a or not sh: log("%s / %s not loaded" % (m, s)); continue
        anc = [c for c in a.get_components_by_class(unreal.SceneComponent) if c.get_name() == 'ShaftAnchor'][0]
        target = sh.get_actor_location()
        rel = a.get_actor_transform().inverse_transform_location(target)
        a.modify(); anc.modify()
        anc.set_editor_property('relative_location', rel)
        a.post_edit_change() if hasattr(a, 'post_edit_change') else None
        anc2 = [c for c in a.get_components_by_class(unreal.SceneComponent) if c.get_name() == 'ShaftAnchor'][0]
        log("%s -> %s: shaft at %s, anchor rel %s, anchor world now %s, shaft var empty=%s" % (m, s, target, rel, anc2.get_world_location(), a.get_editor_property('Shaft') is None))
    log("(not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
