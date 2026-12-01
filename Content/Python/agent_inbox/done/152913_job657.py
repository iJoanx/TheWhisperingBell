import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump657.txt", "w", encoding="utf-8").write("\n".join(out))
def gp(o, n):
    try: return o.get_editor_property(n)
    except Exception as e: return "?"
try:
    EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts = EAS.get_all_level_actors()
    n = 0
    for a in acts:
        if a.is_temporarily_hidden_in_editor():
            a.set_is_temporarily_hidden_in_editor(False); n += 1
    log("un-hidden: %d actors (the sewers are visible again)" % n)
    # actors / meshes with Mount in the name
    for a in acts:
        lab = a.get_actor_label()
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            sm = gp(c, "static_mesh")
            nm = sm.get_name() if sm and sm != "?" else ""
            if "mount" in (lab + nm).lower() or "ucx" in (lab + nm).lower():
                o, e = a.get_actor_bounds(False)
                log("actor %s  mesh %s  visible %s  DF %s  cast %s  extent %.0fx%.0fx%.0f m" % (lab, sm.get_path_name() if nm else None, gp(c, "visible"),
                    gp(c, "affect_distance_field_lighting"), gp(c, "cast_shadow"), e.x / 50, e.y / 50, e.z / 50))
    sm = unreal.load_asset("/Game/Level/Mount/WB_Mount")
    bsu = gp(sm, "body_setup")
    if bsu and bsu != "?":
        ag = gp(bsu, "agg_geom")
        cv = gp(ag, "convex_elems")
        log("WB_Mount collision: %s convex pieces, trace flag %s" % (len(cv) if cv != "?" else "?", gp(bsu, "collision_trace_flag")))
    for n_ in ("distance_field_self_shadow_bias",):
        pass
    bs = unreal.EditorStaticMeshLibrary.get_lod_build_settings(sm, 0)
    log("WB_Mount DF replacement mesh: %s" % gp(bs, "distance_field_replacement_mesh"))
    log("done")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
