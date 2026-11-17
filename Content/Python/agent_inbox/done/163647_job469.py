import unreal, time
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
OUT = D + "dump469.txt"
st = {'start': None, 'last': 0.0, 'lines': ["armed: waiting for Play + water..."], 'done': False}
def flush(): open(OUT, "w", encoding="utf-8").write("\n".join(st['lines']))
flush()
def tick(dt):
    if st['done']: return
    try:
        world = unreal.UnrealEditorSubsystem().get_game_world()
        if not world: return
        pawns = [p for p in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Character)]
        if not pawns: return
        now = time.time()
        live = []
        for p in pawns:
            cmc = p.get_component_by_class(unreal.TWBCharacterMovementComponent)
            if cmc and cmc.is_swimming(): live.append((p, cmc))
        if st['start'] is None:
            if not live: return
            st['start'] = now; st['lines'].append("t  pawn  role  mode  speed  float  cmcTier  abp:IsSwimming SwimSpeedTier  state")
        if now - st['last'] < 0.25: return
        st['last'] = now
        for p, cmc in [(p, p.get_component_by_class(unreal.TWBCharacterMovementComponent)) for p in pawns]:
            if not cmc: continue
            ai = p.get_component_by_class(unreal.SkeletalMeshComponent).get_anim_instance()
            def g(n):
                try: return ai.get_editor_property(n)
                except Exception: return '?'
            state = '?'
            for fn in ('get_current_state_name',):
                try: state = str(ai.get_current_state_name(1))
                except Exception as e: state = 'n/a'
            v = cmc.get_editor_property('velocity')
            st['lines'].append("%.2f %s %s %s %.0f %s %.2f %s %s %s" % (now - st['start'], p.get_name()[-8:], str(p.get_editor_property('role')).split('.')[-1][:-1],
                str(cmc.get_editor_property('movement_mode')).split('.')[-1][:-1], (v.x**2 + v.y**2 + v.z**2) ** 0.5, cmc.is_floating_at_surface(),
                cmc.get_swim_speed_tier(), g('IsSwimming'), g('SwimSpeedTier'), state))
        flush()
        if now - st['start'] > 25:
            st['done'] = True; st['lines'].append("done"); flush(); unreal.unregister_slate_post_tick_callback(st['h'])
    except Exception as e:
        st['lines'].append("err " + str(e)[:200]); flush(); st['done'] = True; unreal.unregister_slate_post_tick_callback(st['h'])
st['h'] = unreal.register_slate_post_tick_callback(tick)
print("armed")
