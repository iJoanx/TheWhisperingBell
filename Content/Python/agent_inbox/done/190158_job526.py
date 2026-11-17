import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump526.txt", "w", encoding="utf-8").write("\n".join(out))
B = '/Game/ThirdPerson/Blueprints/'
SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SL = unreal.SubobjectDataBlueprintFunctionLibrary
try:
    # 1) rats: rat-sized wading
    bp = unreal.load_asset(B + 'CBP_Familiar_Rat'); c = unreal.get_default_object(bp.generated_class()); m = c.get_editor_property('character_movement')
    bp.modify(); m.modify()
    m.set_editor_property('max_wade_depth', 6.0)
    m.set_editor_property('wade_hysteresis', 2.0)
    m.set_editor_property('surface_bob_height', 0.5)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    for n in ('CBP_Familiar_Rat', 'CBP_Rat_Aalayah', 'CBP_Rat_Cookie', 'CBP_Rat_Milka', 'CBP_PC_Hope'):
        b = unreal.load_asset(B + n)
        if n.startswith('CBP_Rat'): unreal.BlueprintEditorLibrary.compile_blueprint(b)
        mm = unreal.get_default_object(b.generated_class()).get_editor_property('character_movement')
        log("%s: wade=%.0f hyst=%.0f bob=%.1f" % (n, mm.get_editor_property('max_wade_depth'), mm.get_editor_property('wade_hysteresis'), mm.get_editor_property('surface_bob_height')))
    # 2) foam inventory
    log("\n-- foam inventory")
    for n in ('BP_Master_PC', 'CBP_PC_Hope', 'CBP_PC_GolKosh', 'CBP_PC_Fishgut', 'CBP_Familiar_Bolita', 'CBP_Familiar_Rat', 'BP_Master_Familiar'):
        b = unreal.load_asset(B + n)
        for hd in SDS.k2_gather_subobject_data_for_blueprint(b):
            d = SL.get_data(hd); o = SL.get_object_for_blueprint(d, b)
            if o is None: continue
            cn = o.get_class().get_name()
            if 'Foam' in cn: log("  %s has %s [%s] inherited=%s" % (n, SL.get_variable_name(d), cn, SL.is_inherited_component(d) if hasattr(SL, 'is_inherited_component') else '?'))
            if isinstance(o, unreal.PrimitiveComponent):
                try:
                    if o.get_editor_property('render_custom_depth'): log("  %s.%s render_custom_depth=True stencil=%s" % (n, SL.get_variable_name(d), o.get_editor_property('custom_depth_stencil_value')))
                except Exception: pass
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for pk in ('/Game/Water/M_WaterFoam',):
        log("  %s exists=%s referenced by %s" % (pk, unreal.EditorAssetLibrary.does_asset_exist(pk), [str(r) for r in ar.get_referencers(pk, unreal.AssetRegistryDependencyOptions())]))
    for a in ar.get_assets_by_path('/Game/Water', recursive=True):
        log("  /Game/Water: %s [%s]" % (a.asset_name, a.asset_class_path.asset_name))
    # who else reads custom depth? (post process materials etc.)
    hits = []
    for a in ar.get_assets_by_path('/Game', recursive=True):
        if str(a.asset_class_path.asset_name) not in ('Material', 'MaterialFunction'): continue
        if any(k in str(a.asset_name).lower() for k in ('outline', 'custom', 'stencil', 'xray')): hits.append(str(a.package_name))
    log("  materials that might use custom depth: %s" % hits)
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
