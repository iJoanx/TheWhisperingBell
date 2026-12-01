import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump655.txt", "w", encoding="utf-8").write("\n".join(out))
def gp(o, n):
    try: return o.get_editor_property(n)
    except Exception: return "?"
try:
    EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = EAS.get_all_level_actors()
    mount = next(a for a in acts if a.get_actor_label() == "WB_Mount")
    mo, me_ = mount.get_actor_bounds(False)
    rows = []
    for a in acts:
        if a is mount: continue
        try: o, e = a.get_actor_bounds(False)
        except Exception: continue
        if e.x <= 0: continue
        # overlapping the mountain's box
        if abs(o.x - mo.x) > me_.x + e.x or abs(o.y - mo.y) > me_.y + e.y or abs(o.z - mo.z) > me_.z + e.z: continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            sm = gp(c, "static_mesh")
            if not sm or sm == "?": continue
            vis = gp(c, "visible"); hig = gp(a, "hidden") if False else a.is_hidden_ed()
            hidden_game = gp(c, "hidden_in_game")
            dfl = gp(c, "affect_distance_field_lighting"); cs = gp(c, "cast_shadow"); chs = gp(c, "cast_hidden_shadow")
            name = sm.get_name()
            rows.append((a.get_actor_label(), name, vis, hidden_game, dfl, cs, chs, round(e.x / 50), round(e.y / 50), round(e.z / 50)))
    log("actors overlapping WB_Mount's box with static meshes: %d" % len(rows))
    from collections import Counter
    cnt = Counter(r[1] for r in rows)
    log("meshes by count: %s" % cnt.most_common(25))
    sus = [r for r in rows if (r[3] is True or r[2] is False or r[6] is True) and r[4] is True]
    log("hidden but affecting distance fields: %d" % len(sus))
    for r in sus[:40]: log("  %s" % (r,))
    kw = [r for r in rows if any(k in (r[0] + r[1]).lower() for k in ("convex", "hull", "ucx", "collision", "block", "rock", "cliff"))]
    log("name matches (convex/hull/ucx/collision/block/rock/cliff): %d" % len(kw))
    for r in kw[:40]: log("  %s" % (r,))
    log("done")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
