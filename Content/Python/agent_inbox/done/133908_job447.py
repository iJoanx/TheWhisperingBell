import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump447.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    SL = unreal.SystemLibrary
    for cv in ('r.Substrate', 'r.RayTracing', 'r.RayTracing.Shadows', 'r.Lumen.HardwareRayTracing', 'r.DynamicGlobalIlluminationMethod', 'r.ReflectionMethod', 'r.Water.SingleLayer', 'r.Water.SingleLayer.ShadersSupportDistanceFieldShadow'):
        try: log("%s = %s" % (cv, SL.get_console_variable_int_value(cv)))
        except Exception as e: log("%s ?" % cv)
    mat = unreal.load_asset('/Game/Level/Streets/Materials/M_Master_Water')
    for p in ('shading_model', 'blend_mode', 'cast_ray_traced_shadows', 'two_sided', 'translucency_lighting_mode'):
        try: log("mat %s = %s" % (p, mat.get_editor_property(p)))
        except Exception as e: log("mat %s n/a" % p)
    mel = unreal.MaterialEditingLibrary
    for prop in ('MP_OPACITY', 'MP_BASE_COLOR', 'MP_EMISSIVE_COLOR', 'MP_ROUGHNESS', 'MP_SPECULAR', 'MP_METALLIC', 'MP_NORMAL'):
        e = mel.get_material_property_input_node(mat, getattr(unreal.MaterialProperty, prop))
        log("%s <- %s" % (prop, e.get_name() if e else None))
    # water meshes in the loaded level (tag Water_Sea / Water_Sewage)
    n = 0
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            tags = [str(t) for t in c.component_tags] + [str(t) for t in a.tags]
            if any(t.startswith('Water_') for t in tags):
                n += 1
                if n <= 6:
                    mats = [m.get_name() if m else None for m in c.get_materials()]
                    log("water %s/%s tags=%s cast_shadow=%s rt_group=%s mats=%s" % (a.get_actor_label(), c.get_name(), tags, c.get_editor_property('cast_shadow'), c.get_editor_property('ray_tracing_group_id') if hasattr(c, 'ray_tracing_group_id') else '-', mats))
    log("water components found: %d" % n)
    # parameter collections (day/night values?)
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'MaterialParameterCollection')):
        pn = str(a.package_name)
        if pn.startswith('/Game'):
            mpc = a.get_asset()
            log("MPC %s scalars=%s vectors=%s" % (pn, [str(s.parameter_name) for s in mpc.get_editor_property('scalar_parameters')], [str(v.parameter_name) for v in mpc.get_editor_property('vector_parameters')]))
    # sky atmosphere / directional lights present?
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        cn = a.get_class().get_name()
        if cn in ('SkyAtmosphere', 'DirectionalLight', 'SkyLight') or 'Sky' in cn or 'DayNight' in cn:
            log("sky/light actor: %s [%s]" % (a.get_actor_label(), cn))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
