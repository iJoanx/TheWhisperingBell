import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump565.txt", "w", encoding="utf-8").write("\n".join(out))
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
    for pp in [unreal.EditorAssetLibrary.find_asset_data(p).package_name for p in [x for x in [str(a.package_name) for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game', recursive=True) if str(a.asset_name) == 'M_Houses_Master']]]:
        m = unreal.load_asset(str(pp))
        log("== %s" % pp)
        walk(m, MEL.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR), 0, set())
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
