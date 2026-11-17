import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for a in ar.get_assets_by_path('/Game', recursive=True):
        n = str(a.asset_name); c = str(a.asset_class_path.asset_name)
        if c == 'InputAction' and 'Jump' in n:
            ia = unreal.load_asset(str(a.package_name))
            trig = [t.get_class().get_name() for t in ia.get_editor_property('triggers')]
            out.append("%s triggers=%s value_type=%s" % (a.package_name, trig, ia.get_editor_property('value_type')))
        if c == 'InputMappingContext':
            imc = unreal.load_asset(str(a.package_name))
            for m in imc.get_editor_property('default_key_mappings').get_editor_property('mappings') if hasattr(imc.get_editor_property('default_key_mappings'), 'get_editor_property') else imc.get_editor_property('mappings'):
                act = m.get_editor_property('action')
                if act and 'Jump' in act.get_name():
                    out.append("  %s: %s key=%s triggers=%s" % (n, act.get_path_name(), m.get_editor_property('key').get_editor_property('key_name'), [t.get_class().get_name() for t in m.get_editor_property('triggers')]))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1200:])
open(D + "dump509.txt", "w").write("\n".join(out))
