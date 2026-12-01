import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump639.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    d = {}
    for n in ('SM_Towers_Towers_140', 'SM_Towers_Towers_141'):
        m = unreal.load_asset('/Game/Houses/Meshes/' + n)
        bs = SMS.get_lod_build_settings(m, 0)
        props = {}
        for k in dir(bs):
            if k.startswith('_'): continue
            try:
                v = bs.get_editor_property(k); props[k] = str(v)
            except Exception: pass
        for k in ('light_map_coordinate_index', 'light_map_resolution', 'lod_group', 'allow_cpu_access', 'nanite_settings'):
            try: props['mesh.' + k] = str(m.get_editor_property(k))
            except Exception: pass
        try: props['import'] = m.get_editor_property('asset_import_data').get_first_filename()
        except Exception as e: props['import'] = str(e)[:80]
        d[n] = props
    a, b = d['SM_Towers_Towers_140'], d['SM_Towers_Towers_141']
    log("differences (140 vs 141):")
    for k in sorted(set(a) | set(b)):
        if a.get(k) != b.get(k): log("  %s: %s | %s" % (k, a.get(k), b.get(k)))
    log("140 full settings: %s" % a)
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
