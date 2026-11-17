import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump564.txt", "w", encoding="utf-8").write("\n".join(out))
KEYS = ('generate_light_map_uv', 'computed_light_map_resolution', 'reuse_mesh_lightmap_u_vs', 'target_light_map_resolution')
try:
    for p in ('/Game/Levels/PersistentLevel_HLODLayer_Instanced', '/Game/Levels/PersistentLevel_HLODLayer_Merged'):
        l = unreal.load_asset(p); s = l.get_editor_property('hlod_builder_settings'); mm = s.get_editor_property('mesh_merge_settings')
        before = {}
        for k in KEYS:
            try: before[k] = mm.get_editor_property(k)
            except Exception: pass
        l.modify(); s.modify()
        mm.set_editor_property('generate_light_map_uv', False)
        s.set_editor_property('mesh_merge_settings', mm)
        after = s.get_editor_property('mesh_merge_settings').get_editor_property('generate_light_map_uv')
        log("%s: before %s -> generate_light_map_uv=%s (not saved)" % (p.split('/')[-1], before, after))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
