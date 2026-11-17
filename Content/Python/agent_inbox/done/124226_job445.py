import unreal, time
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
OUT = D + "dump445.txt"
state = {'start': None, 'last': 0.0, 'lines': ["waiting for PIE + swimming..."], 'done': False, 'consts': False}
def flush(): open(OUT, "w", encoding="utf-8").write("\n".join(state['lines']))
flush()
def tick(dt):
    if state['done']: return
    try:
        world = unreal.UnrealEditorSubsystem().get_game_world()
        if not world: return
        pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
        if not pawn: return
        cmc = pawn.get_component_by_class(unreal.TWBCharacterMovementComponent)
        if not cmc: return
        now = time.time()
        if not state['consts']:
            cap = pawn.get_component_by_class(unreal.CapsuleComponent)
            mesh = pawn.get_component_by_class(unreal.SkeletalMeshComponent)
            state['lines'].append("pawn %s BaseEyeHeight=%.1f capsuleHalf=%.1f meshRel=%s" % (pawn.get_name(), pawn.get_editor_property('base_eye_height'), cap.get_scaled_capsule_half_height(), mesh.get_editor_property('relative_location')))
            for pn in ('surface_eye_clearance', 'surface_swim_eye_clearance', 'buoyancy', 'max_swim_speed', 'surface_catch_depth', 'swim_capsule_half_height'):
                try: state['lines'].append("  %s=%s" % (pn, cmc.get_editor_property(pn)))
                except Exception as e: state['lines'].append("  %s n/a" % pn)
            state['consts'] = True; flush()
        if state['start'] is None:
            if not cmc.is_swimming(): return
            state['start'] = now; state['lines'].append("t  capZ  headZ  vXY  vZ  mode float alpha tier  capHalf")
        if now - state['last'] < 0.25: return
        state['last'] = now
        cap = pawn.get_component_by_class(unreal.CapsuleComponent)
        mesh = pawn.get_component_by_class(unreal.SkeletalMeshComponent)
        v = cmc.get_editor_property('velocity'); loc = pawn.get_actor_location()
        head = mesh.get_socket_location('head')
        state['lines'].append("%.2f %.0f %.0f %.0f %.0f %s %s %.2f %.2f %.0f" % (now - state['start'], loc.z, head.z, (v.x**2 + v.y**2) ** 0.5, v.z,
            str(cmc.get_editor_property('movement_mode')).split('.')[-1][:-1], cmc.is_floating_at_surface(), cmc.get_surface_swim_alpha(), cmc.get_swim_speed_tier(), cap.get_scaled_capsule_half_height()))
        flush()
        if now - state['start'] > 25:
            state['done'] = True; state['lines'].append("done"); flush()
            unreal.unregister_slate_post_tick_callback(state['h'])
    except Exception as e:
        state['lines'].append("err " + str(e)[:200]); flush(); state['done'] = True
        unreal.unregister_slate_post_tick_callback(state['h'])
state['h'] = unreal.register_slate_post_tick_callback(tick)
print("sampler armed")
