import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump621.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    lib = unreal.MaterialEditingLibrary
    mat = unreal.load_asset('/Game/Houses/M_Houses_Master')
    log("material: %s blend=%s shading=%s fully_rough=%s two_sided=%s" % (mat.get_path_name(), mat.get_editor_property('blend_mode'), mat.get_editor_property('shading_model'), mat.get_editor_property('fully_rough'), mat.get_editor_property('two_sided')))
    seen = {}; stack = []
    for p in ('MP_BASE_COLOR', 'MP_EMISSIVE_COLOR', 'MP_SPECULAR', 'MP_ROUGHNESS', 'MP_NORMAL', 'MP_OPACITY', 'MP_WORLD_POSITION_OFFSET', 'MP_METALLIC', 'MP_AMBIENT_OCCLUSION'):
        try:
            n = lib.get_material_property_input_node(mat, getattr(unreal.MaterialProperty, p))
            if n: stack.append(n)
        except Exception: pass
    while stack:
        e = stack.pop()
        if e.get_name() in seen: continue
        seen[e.get_name()] = e
        try: stack += [x for x in lib.get_inputs_for_material_expression(mat, e) if x]
        except Exception: pass
    exprs = list(seen.values())
    log("connected expressions: %d" % len(exprs))
    for e in exprs:
        c = e.get_class().get_name().replace('MaterialExpression', '')
        props = {}
        for k in ('parameter_name', 'coordinate_index', 'default_value', 'r', 'const_a', 'const_b', 'text', 'description', 'group', 'output_type'):
            try:
                v = e.get_editor_property(k)
                if v not in (None, '') and str(v) != 'None': props[k] = str(v)[:60]
            except Exception: pass
        try:
            col = e.get_editor_property('collection'); props['collection'] = col.get_path_name() if col else None
        except Exception: pass
        try:
            ins = lib.get_inputs_for_material_expression(mat, e)
            names = lib.get_material_expression_input_names(e) if hasattr(lib, 'get_material_expression_input_names') else []
            props['in'] = [("%s<-%s" % (names[i] if i < len(names) else i, x.get_name() if x else None)) for i, x in enumerate(ins) if x]
        except Exception as ex: props['in_err'] = str(ex)[:80]
        log("%s [%s] pos=(%d,%d) %s" % (e.get_name(), c, e.get_editor_property('material_expression_editor_x'), e.get_editor_property('material_expression_editor_y'), props))
        if c == 'Custom':
            open(D + "dump621_custom_%s.hlsl" % e.get_name(), "w", encoding="utf-8").write(e.get_editor_property('code'))
            log("   custom inputs: %s" % [i.get_editor_property('input_name') for i in e.get_editor_property('inputs')])
    for p in ('MP_BASE_COLOR', 'MP_EMISSIVE_COLOR', 'MP_SPECULAR', 'MP_ROUGHNESS', 'MP_NORMAL', 'MP_OPACITY', 'MP_WORLD_POSITION_OFFSET'):
        try:
            n = lib.get_material_property_input_node(mat, getattr(unreal.MaterialProperty, p))
            log("output %s <- %s" % (p, n.get_name() if n else None))
        except Exception as ex: log("output %s err %s" % (p, str(ex)[:80]))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
