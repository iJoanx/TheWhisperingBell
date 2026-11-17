import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump448.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    n = 0
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        cn = a.get_class().get_name()
        if cn in ('SkyAtmosphere', 'DirectionalLight', 'SkyLight', 'ExponentialHeightFog') or 'Sky' in cn or 'Day' in cn or 'Sun' in cn:
            log("sky/light actor: %s [%s]" % (a.get_actor_label(), cn))
        for c in a.get_components_by_class(unreal.MeshComponent):
            tags = [str(t) for t in c.component_tags] + [str(t) for t in a.tags]
            mats = [m.get_name() if m else '' for m in c.get_materials()]
            if 'Water_Sea' in tags or any('Master_Water' in m for m in mats):
                n += 1
                if n <= 8:
                    log("SEA %s/%s [%s] tags=%s cast_shadow=%s mats=%s" % (a.get_actor_label(), c.get_name(), c.get_class().get_name(), tags, c.get_editor_property('cast_shadow'), mats))
    log("sea components: %d" % n)
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'MaterialParameterCollection')):
        pn = str(a.package_name)
        if pn.startswith('/Game'):
            mpc = a.get_asset()
            log("MPC %s scalars=%s vectors=%s" % (pn, [str(s.get_editor_property('parameter_name')) for s in mpc.get_editor_property('scalar_parameters')], [str(v.get_editor_property('parameter_name')) for v in mpc.get_editor_property('vector_parameters')]))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
