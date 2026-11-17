import unreal, time
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
OUT = D + "dump471.txt"
st = {'start': None, 'last': 0.0, 'lines': ["armed v2 (all PIE worlds)..."], 'done': False}
def flush(): open(OUT, "w", encoding="utf-8").write("\n".join(st['lines']))
flush()
def worlds():
    try: return list(unreal.EditorLevelLibrary.get_pie_worlds(False))
    except Exception:
        w = unreal.UnrealEditorSubsystem().get_game_world(); return [w] if w else []
def tick(dt):
    if st['done']: return
    try:
        ws = worlds()
        if not ws: return
        now = time.time()
        rows = []
        any_swim = False
        for wi, w in enumerate(ws):
            for p in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Character):
                cmc = p.get_component_by_class(unreal.TWBCharacterMovementComponent)
                if not cmc: continue
                sw = cmc.is_swimming(); any_swim = any_swim or sw
                if not sw: continue
                v = cmc.get_editor_property('velocity'); a = cmc.get_current_acceleration()
                loc = p.get_actor_location()
                rows.append("W%d %s %-14s local=%s spd=%.0f vz=%.0f acc=%.0f max=%.0f float=%s tier=%.2f z=%.0f" % (
                    wi, p.get_name()[-8:], str(p.get_editor_property('role')).split('.')[-1][:-1], p.is_locally_controlled(),
                    (v.x**2 + v.y**2) ** 0.5, v.z, (a.x**2 + a.y**2 + a.z**2) ** 0.5, cmc.get_max_speed(), cmc.is_floating_at_surface(), cmc.get_swim_speed_tier(), loc.z))
        if st['start'] is None:
            if not any_swim: return
            st['start'] = now; st['lines'].append("worlds: %d" % len(ws))
        if now - st['last'] < 0.33: return
        st['last'] = now
        st['lines'].append("t=%.2f" % (now - st['start'])); st['lines'] += ["   " + r for r in rows]
        flush()
        if now - st['start'] > 25:
            st['done'] = True; st['lines'].append("done"); flush(); unreal.unregister_slate_post_tick_callback(st['h'])
    except Exception as e:
        st['lines'].append("err " + str(e)[:200]); flush(); st['done'] = True; unreal.unregister_slate_post_tick_callback(st['h'])
st['h'] = unreal.register_slate_post_tick_callback(tick)
print("armed")
