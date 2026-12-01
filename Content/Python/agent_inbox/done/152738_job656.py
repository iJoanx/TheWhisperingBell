import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump656.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = EAS.get_all_level_actors()
    mount = next(a for a in acts if a.get_actor_label() == "WB_Mount")
    mo, me_ = mount.get_actor_bounds(False)
    n = 0; names = []
    for a in acts:
        if a is mount: continue
        try: o, e = a.get_actor_bounds(False)
        except Exception: continue
        if abs(o.x - mo.x) > me_.x + e.x or abs(o.y - mo.y) > me_.y + e.y or abs(o.z - mo.z) > me_.z + e.z: continue
        ms = [c.get_editor_property("static_mesh") for c in a.get_components_by_class(unreal.StaticMeshComponent)]
        ms = [m.get_name() for m in ms if m]
        if any(m.startswith(("Passage", "Water12", "Water20", "SM_SewerHub")) for m in ms):
            a.set_is_temporarily_hidden_in_editor(True); n += 1
    log("temporarily hidden in the editor (not saved): %d sewer actors inside the mountain's area" % n)
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
