import unreal, json
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump501.txt", "w", encoding="utf-8").write("\n".join(out))
B = '/Game/ThirdPerson/Blueprints/'
RATS = ('CBP_Familiar_Rat', 'CBP_Rat_Aalayah', 'CBP_Rat_Cookie', 'CBP_Rat_Milka')
SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
SL = unreal.SubobjectDataBlueprintFunctionLibrary
CPROPS = ('relative_location', 'relative_rotation', 'relative_scale3d', 'target_arm_length', 'socket_offset', 'target_offset', 'use_pawn_control_rotation', 'do_collision_test',
          'field_of_view', 'skeletal_mesh_asset', 'anim_class', 'capsule_half_height', 'capsule_radius', 'visible', 'hidden_in_game', 'owner_no_see', 'only_owner_see', 'enable_camera_lag', 'enable_camera_rotation_lag', 'auto_activate', 'cast_shadow', 'render_custom_depth')
MPROPS = ('max_walk_speed', 'max_walk_speed_crouched', 'jump_z_velocity', 'gravity_scale', 'air_control', 'rotation_rate', 'orient_rotation_to_movement', 'use_controller_desired_rotation', 'max_swim_speed', 'buoyancy',
          'braking_deceleration_walking', 'max_acceleration', 'ground_friction', 'can_walk_off_ledges_when_crouching', 'max_step_height', 'walkable_floor_angle', 'mass', 'nav_agent_props')
APROPS = ('jump_max_hold_time', 'jump_max_count', 'use_controller_rotation_yaw', 'use_controller_rotation_pitch', 'base_eye_height', 'crouched_eye_height', 'auto_possess_player', 'auto_possess_ai', 'ai_controller_class', 'replicates', 'replicate_movement')
def sv(v): return v.get_path_name() if hasattr(v, 'get_path_name') else str(v)
def snap(bp):
    r = {}
    for hd in SDS.k2_gather_subobject_data_for_blueprint(bp):
        d = SL.get_data(hd); o = SL.get_object(d)
        if o is None or not isinstance(o, unreal.ActorComponent): continue
        n = str(SL.get_variable_name(d))
        for k in CPROPS:
            try: r["%s.%s" % (n, k)] = sv(o.get_editor_property(k))
            except Exception: pass
    cdo = unreal.get_default_object(bp.generated_class())
    cmc = cdo.get_editor_property('character_movement')
    for k in MPROPS:
        try: r["CMC.%s" % k] = sv(cmc.get_editor_property(k))
        except Exception: pass
    for k in APROPS:
        try: r["Actor.%s" % k] = sv(cdo.get_editor_property(k))
        except Exception: pass
    return r
try:
    before = {n: snap(unreal.load_asset(B + n)) for n in RATS}
    rat = unreal.load_asset(B + 'CBP_Familiar_Rat')
    pc = unreal.load_asset(B + 'BP_Master_PC')
    unreal.BlueprintEditorLibrary.reparent_blueprint(rat, pc.generated_class())
    unreal.BlueprintEditorLibrary.compile_blueprint(rat)
    for n in RATS[1:]: unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(B + n))
    log("reparented CBP_Familiar_Rat -> BP_Master_PC (not saved)")
    after = {n: snap(unreal.load_asset(B + n)) for n in RATS}
    open(D + "snap501.json", "w").write(json.dumps({'before': before, 'after': after}, indent=1))
    for n in RATS:
        diffs = [(k, before[n].get(k), after[n].get(k)) for k in sorted(set(before[n]) | set(after[n])) if before[n].get(k) != after[n].get(k)]
        log("== %s: %d differences" % (n, len(diffs)))
        for k, a, b in diffs: log("   %s: %s  ->  %s" % (k, str(a)[:120], str(b)[:120]))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
