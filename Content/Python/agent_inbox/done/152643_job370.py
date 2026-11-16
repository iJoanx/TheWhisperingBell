import unreal
out = []
try:
    m = unreal.load_asset('/Game/Houses/M_Houses_Master')
    st = unreal.MaterialEditingLibrary.get_statistics(m)
    for p in ('num_vertex_shader_instructions', 'num_pixel_shader_instructions', 'num_samplers', 'num_vertex_texture_samples', 'num_pixel_texture_samples', 'num_virtual_texture_samples', 'num_uv_scalars', 'num_interpolator_scalars'):
        try: out.append("%s = %s" % (p, st.get_editor_property(p)))
        except Exception as e: out.append("%s ?" % p)
    for a in ('HouseArray', 'MaskArray', 'T_WardPalette'):
        t = unreal.load_asset('/Game/Houses/' + a)
        out.append("%s filter %s, mips %s" % (a, t.get_editor_property('filter'), t.get_editor_property('mip_gen_settings')))
    for p in ('blend_mode', 'shading_model', 'two_sided', 'use_full_precision' ):
        try: out.append("%s = %s" % (p, m.get_editor_property(p)))
        except Exception: pass
    out.append("used in: %s" % [k for k in ('used_with_nanite', 'used_with_instanced_static_meshes') if m.get_editor_property(k)])
    out.append("material domain lighting: %s" % m.get_editor_property('shading_model'))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1200:])
open(r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump370.txt", "w").write("\n".join(out))
