import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump555.txt", "w", encoding="utf-8").write("\n".join(out))
MEL = unreal.MaterialEditingLibrary
def desc(e):
    cn = e.get_class().get_name().replace('MaterialExpression', '')
    s = "%s(%s)" % (cn, e.get_name().replace('MaterialExpression', ''))
    for p in ('parameter_name', 'r', 'constant', 'default_value', 'scene_texture_id', 'collection', 'parameter_name', 'const_a', 'const_b', 'code'):
        try:
            v = e.get_editor_property(p)
            if hasattr(v, 'get_name'): v = v.get_name()
            s += " %s=%s" % (p, str(v)[:120].replace('\n', ' | '))
        except Exception: pass
    return s
def walk(mat, e, depth, seen):
    if e is None: return
    key = e.get_name()
    if key in seen:
        log("  " * depth + "-> " + key + " (see above)"); return
    seen.add(key)
    log("  " * depth + desc(e))
    try:
        names = MEL.get_material_expression_input_names(e)
        ins = MEL.get_inputs_for_material_expression(mat, e)
    except Exception: return
    for nm, x in zip(names, ins):
        if x is not None:
            log("  " * (depth + 1) + "[%s]" % nm); walk(mat, x, depth + 2, seen)
try:
    for pp in ('/Game/Water/M_PP_Underwater_Sea',):
        m = unreal.load_asset(pp)
        log("== %s" % pp)
        walk(m, MEL.get_material_property_input_node(m, unreal.MaterialProperty.MP_EMISSIVE_COLOR), 0, set())
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
try:
    mm = unreal.load_asset('/Game/Water/M_PP_Underwater_Sea')
    log("blendable_location=%s" % mm.get_editor_property('blendable_location'))
    for mp in ('/Game/NightSky/MPC_Date', '/Game/Water/MPC_Water'):
        c = unreal.load_asset(mp)
        w = unreal.UnrealEditorSubsystem().get_editor_world()
        for p in c.get_editor_property('scalar_parameters'):
            n = p.get_editor_property('parameter_name')
            log("%s.%s editor value=%s" % (mp.split('/')[-1], n, unreal.KismetMaterialLibrary.get_scalar_parameter_value(w, c, n)))
except Exception:
    import traceback; log(traceback.format_exc()[-800:])
