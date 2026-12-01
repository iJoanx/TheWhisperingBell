import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump635.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    SMS = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for n in ('SM_Towers_Towers_140', 'SM_Towers_Towers_141', 'SM_Towers_Towers_139'):
        m = unreal.load_asset('/Game/Houses/Meshes/' + n)
        bs = SMS.get_lod_build_settings(m, 0)
        md = m.get_static_mesh_description(0)
        cnt = md.get_vertex_instance_count()
        uvs = {}
        for ch in range(SMS.get_num_uv_channels(m, 0)):
            vals = set()
            for vi in range(0, cnt, max(1, cnt // 40)):
                uv = md.get_vertex_instance_uv(unreal.VertexInstanceID(vi), ch); vals.add((round(uv.x, 2), round(uv.y, 2)))
            uvs[ch] = sorted(vals)[:6]
        mats = [s.get_editor_property('material_interface').get_name() if s.get_editor_property('material_interface') else None for s in m.get_editor_property('static_materials')]
        log("%s: lods=%d uvch=%d fullprec=%s verts=%d materials=%s nanite=%s" % (n, SMS.get_lod_count(m), SMS.get_num_uv_channels(m, 0), bs.get_editor_property('use_full_precision_u_vs'), cnt, mats, m.get_editor_property('nanite_settings').get_editor_property('enabled')))
        for ch, v in uvs.items(): log("   uv%d sample: %s" % (ch, v))
    acts = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label() in ('SM_Towers_Towers_140', 'SM_Towers_Towers_141')]
    for a in acts:
        c = a.static_mesh_component
        log("actor %s mesh=%s override materials=%s" % (a.get_actor_label(), c.static_mesh.get_name() if c.static_mesh else None, [x.get_name() if x else None for x in c.get_editor_property('override_materials')]))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
