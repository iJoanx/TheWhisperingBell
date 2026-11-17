import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump463.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    eal = unreal.EditorAssetLibrary
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    log("current level: " + ues.get_editor_world().get_path_name())
    # foam material state on disk / in memory
    mat = unreal.load_asset('/Game/Water/M_WaterFoam')
    cu = [e for e in unreal.ObjectIterator(unreal.MaterialExpressionCustom) if e.get_outer() == mat][0]
    srcs = unreal.MaterialEditingLibrary.get_inputs_for_material_expression(mat, cu)
    log("M_WaterFoam: body code %s, unconnected inputs %d" % ('TWB_SEGD' in cu.get_editor_property('code'), sum(1 for s in srcs if s is None)))
    # what the main level's post-process uses (only if it is a real asset)
    pp_assets = []
    for a in eas.get_all_level_actors():
        if isinstance(a, unreal.PostProcessVolume) and a.get_editor_property('unbound'):
            for wb in a.get_editor_property('settings').get_editor_property('weighted_blendables').get_editor_property('array'):
                o = wb.get_editor_property('object')
                if o:
                    p = o.get_path_name()
                    log("main PP blendable: %s [%s]" % (p, o.get_class().get_name()))
                    if ':' not in p and eal.does_asset_exist(p.split('.')[0]): pp_assets.append(p.split('.')[0])
    if not pp_assets:
        pp_assets = [p for p in ('/Game/Water/M_PP_Underwater_Sea', '/Game/Water/M_PP_Underwater_Sewage') if eal.does_asset_exist(p)]
    log("post-process assets to use: " + str(pp_assets))
    dn = unreal.load_object(None, '/Game/Level/WhisperingBell/BP_DayNightCycle.BP_DayNightCycle_C')
    if not dn:
        ar = unreal.AssetRegistryHelpers.get_asset_registry()
        for ad in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'Blueprint')):
            if str(ad.asset_name) == 'BP_DayNightCycle':
                dn = unreal.load_object(None, '%s.BP_DayNightCycle_C' % ad.package_name); break
    log("daynight class: %s" % (dn.get_path_name() if dn else None))
    # fresh test level (the old one may be half-saved): new name to be safe
    path = '/Game/Levels/Test/L_SwimTest2'
    if eal.does_asset_exist(path):
        les.load_level(path); log("loaded existing " + path)
        for a in eas.get_all_level_actors():
            if a.get_actor_label() in ('Seabed', 'Land', 'ShoreRamp', 'TestSea', 'PlayerStart_1', 'PlayerStart_2', 'DayNightCycle', 'PP_Unbound'): eas.destroy_actor(a)
    else:
        log("new_level -> %s" % les.new_level(path, False))
    cube = unreal.load_asset('/Engine/BasicShapes/Cube'); plane = unreal.load_asset('/Engine/BasicShapes/Plane')
    def block(label, loc, scale, rot=unreal.Rotator(0, 0, 0)):
        a = eas.spawn_actor_from_object(cube, loc, rot); a.set_actor_label(label); a.set_actor_scale3d(scale); return a
    block('Seabed', unreal.Vector(0, 0, -450), unreal.Vector(60, 60, 1))
    block('Land', unreal.Vector(4000, 0, -220), unreal.Vector(20, 60, 5))
    block('ShoreRamp', unreal.Vector(2250, 0, -195), unreal.Vector(15.6, 60, 0.5), unreal.Rotator(roll=0, pitch=16, yaw=0))
    sea = eas.spawn_actor_from_object(plane, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
    sea.set_actor_label('TestSea'); sea.set_actor_scale3d(unreal.Vector(80, 80, 1))
    smc = sea.get_component_by_class(unreal.StaticMeshComponent)
    smc.set_material(0, unreal.load_asset('/Game/Level/Streets/Materials/M_Master_Water_Inst'))
    smc.set_editor_property('component_tags', [unreal.Name('Water_Sea')])
    smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    smc.set_editor_property('cast_shadow', False)
    for i, y in enumerate((-250, 250)):
        eas.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(3800, y, 130), unreal.Rotator(0, 0, 180)).set_actor_label('PlayerStart_%d' % (i + 1))
    if dn:
        eas.spawn_actor_from_class(dn, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)).set_actor_label('DayNightCycle')
    ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
    ppv.set_actor_label('PP_Unbound'); ppv.set_editor_property('unbound', True)
    s = ppv.get_editor_property('settings'); wbs = s.get_editor_property('weighted_blendables')
    arr = []
    for p in pp_assets:
        wb = unreal.WeightedBlendable(); wb.set_editor_property('weight', 1.0); wb.set_editor_property('object', unreal.load_asset(p)); arr.append(wb)
    wbs.set_editor_property('array', arr); s.set_editor_property('weighted_blendables', wbs); ppv.set_editor_property('settings', s)
    log("L_SwimTest2 built (not saved); blendables are assets only")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
