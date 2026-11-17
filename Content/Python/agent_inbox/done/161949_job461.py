import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump461.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    # 1) from the current (main) level: the day/night class and the post-process blendables (underwater look)
    daynight_cls = None; blendables = None
    for a in eas.get_all_level_actors():
        cn = a.get_class().get_name()
        if cn == 'BP_DayNightCycle_C' and daynight_cls is None:
            daynight_cls = a.get_class()
        if isinstance(a, unreal.PostProcessVolume) and a.get_editor_property('unbound') and blendables is None:
            s = a.get_editor_property('settings')
            wb = s.get_editor_property('weighted_blendables')
            if len(wb.get_editor_property('array')) > 0:
                blendables = wb
    log("daynight class: %s, pp blendables: %s" % (daynight_cls.get_name() if daynight_cls else None, len(blendables.get_editor_property('array')) if blendables else 0))
    # 2) new (non world-partition) level
    path = '/Game/Levels/Test/L_SwimTest'
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        les.load_level(path); log("loaded existing " + path)
    else:
        ok = les.new_level(path, False); log("new_level %s -> %s" % (path, ok))
    cube = unreal.load_asset('/Engine/BasicShapes/Cube'); plane = unreal.load_asset('/Engine/BasicShapes/Plane')
    water_mi = unreal.load_asset('/Game/Level/Streets/Materials/M_Master_Water_Inst')
    def block(label, loc, scale, rot=unreal.Rotator(0, 0, 0)):
        a = eas.spawn_actor_from_object(cube, loc, rot)
        a.set_actor_label(label); a.set_actor_scale3d(scale); return a
    # seabed 4 m under the surface, a ramp up to a beach, land
    block('Seabed', unreal.Vector(0, 0, -450), unreal.Vector(60, 60, 1))
    block('Land', unreal.Vector(4000, 0, -220), unreal.Vector(20, 60, 5))
    block('ShoreRamp', unreal.Vector(2250, 0, -195), unreal.Vector(15.6, 60, 0.5), unreal.Rotator(roll=0, pitch=16, yaw=0))
    # sea: plane at Z=0 with the real water material, tagged so the swim system finds it
    sea = eas.spawn_actor_from_object(plane, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
    sea.set_actor_label('TestSea'); sea.set_actor_scale3d(unreal.Vector(80, 80, 1))
    smc = sea.get_component_by_class(unreal.StaticMeshComponent)
    smc.set_material(0, water_mi)
    smc.set_editor_property('component_tags', [unreal.Name('Water_Sea')])
    smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    smc.set_editor_property('cast_shadow', False)
    # two player starts on the beach
    for i, y in enumerate((-250, 250)):
        ps = eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(3800, y, 130), unreal.Rotator(0, 0, 180))
        ps.set_actor_label('PlayerStart_%d' % (i + 1))
    # lighting: the project's day/night cycle if available (sun has the forward shading priority fix)
    if daynight_cls:
        eas.spawn_actor_from_class(daynight_cls, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)).set_actor_label('DayNightCycle')
    else:
        eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 500), unreal.Rotator(roll=0, pitch=-45, yaw=30))
        eas.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 600), unreal.Rotator(0, 0, 0))
        eas.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
    # underwater post-process, same blendables as the main level
    ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
    ppv.set_actor_label('PP_Unbound'); ppv.set_editor_property('unbound', True)
    if blendables:
        s = ppv.get_editor_property('settings'); s.set_editor_property('weighted_blendables', blendables); ppv.set_editor_property('settings', s)
    log("L_SwimTest built: seabed -400, sea at 0 (Water_Sea), ramp to a beach at +30, 2 player starts, lighting, post-process (not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
