import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump553.txt", "w", encoding="utf-8").write("\n".join(out))
MEL = unreal.MaterialEditingLibrary; MP = unreal.MaterialProperty
aes = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
try:
    # 1) sewer: fixed darker fog, no elevation
    pp = '/Game/Water/M_PP_Underwater_Sewage'
    m = unreal.load_asset(pp); aes.close_all_editors_for_asset(m)
    root = MEL.get_material_property_input_node(m, MP.MP_EMISSIVE_COLOR)
    inner = MEL.get_inputs_for_material_expression(m, root)[1]
    mul = dict(zip(MEL.get_material_expression_input_names(inner), MEL.get_inputs_for_material_expression(m, inner)))['B']
    lerp = dict(zip(MEL.get_material_expression_input_names(mul), MEL.get_inputs_for_material_expression(m, mul)))['B']
    if lerp is not None and lerp.get_class().get_name() == 'MaterialExpressionLinearInterpolate':
        parts = dict(zip(MEL.get_material_expression_input_names(lerp), MEL.get_inputs_for_material_expression(m, lerp)))
        x = lerp.get_editor_property('material_expression_editor_x'); y = lerp.get_editor_property('material_expression_editor_y')
        p = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, x, y)
        p.set_editor_property('parameter_name', 'FogBrightness'); p.set_editor_property('default_value', 0.3)
        MEL.connect_material_expressions(p, '', mul, 'B')
        for k in ('A', 'Alpha'):
            if parts.get(k) is not None: MEL.delete_material_expression(m, parts[k])
        MEL.delete_material_expression(m, lerp)
        MEL.recompile_material(m)
        log("sewer: fog colour x FogBrightness (0.3), elevation removed (not saved)")
    else:
        log("sewer: unexpected graph, skipped (%s)" % (lerp.get_name() if lerp else None))
    # 2) what lights things at night?
    bp = unreal.load_asset('/Game/NightSky/BP_DayNightCycle'); cdo = unreal.get_default_object(bp.generated_class())
    for k in ('NightColor', 'DayColor'):
        try: log("BP_DayNightCycle %s = %s" % (k, cdo.get_editor_property(k)))
        except Exception as e: log("%s err %s" % (k, str(e)[:80]))
    world = unreal.UnrealEditorSubsystem().get_editor_world()
    for a in unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor):
        for c in a.get_components_by_class(unreal.LightComponent):
            if isinstance(c, (unreal.DirectionalLightComponent, unreal.SkyLightComponent)) or 'DayNight' in a.get_name():
                try: col = c.get_editor_property('light_color')
                except Exception: col = '?'
                log("%s.%s [%s] color=%s intensity=%s visible=%s" % (a.get_actor_label(), c.get_name(), c.get_class().get_name(), col, c.get_editor_property('intensity'), c.is_visible()))
        for c in a.get_components_by_class(unreal.SkyLightComponent):
            log("%s.%s skylight color=%s intensity=%s" % (a.get_actor_label(), c.get_name(), c.get_editor_property('light_color'), c.get_editor_property('intensity')))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
