import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump648.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    lib = unreal.MaterialEditingLibrary
    mat = unreal.load_asset('/Game/Houses/M_Houses_Master')
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(mat)
    seen = {}; stack = []
    for p in ('MP_BASE_COLOR', 'MP_EMISSIVE_COLOR', 'MP_SPECULAR', 'MP_ROUGHNESS', 'MP_NORMAL', 'MP_METALLIC'):
        n = lib.get_material_property_input_node(mat, getattr(unreal.MaterialProperty, p))
        if n: stack.append(n)
    while stack:
        e = stack.pop()
        if e.get_name() in seen: continue
        seen[e.get_name()] = e
        stack += [x for x in lib.get_inputs_for_material_expression(mat, e) if x]
    def pname(e):
        try: return str(e.get_editor_property('parameter_name'))
        except Exception: return ''
    def desc(e):
        try: return str(e.get_editor_property('description'))
        except Exception: return ''
    byp = {pname(e): e for e in seen.values() if pname(e)}
    px = [e for e in seen.values() if desc(e) == 'HouseTiles'][0]
    code = px.get_editor_property('code')
    OLD = "float2 qS = UV0;"
    NEW = "float2 qS = UV0 * RoofUVScale;                                  // RoofUVScale (material parameter): < 1 = bigger roof tiles = lower pixel density"
    if "RoofUVScale" in code:
        log("code already has RoofUVScale")
    else:
        assert code.count(OLD) == 1, "pattern count %d" % code.count(OLD)
        code = code.replace(OLD, NEW)
    old_names = [str(i.get_editor_property('input_name')) for i in px.get_editor_property('inputs')]
    old_src = dict(zip(old_names, lib.get_inputs_for_material_expression(mat, px)))
    log("inputs before: %s" % {k: (v.get_name() if v else None) for k, v in old_src.items()})
    new_names = old_names + ([] if 'RoofUVScale' in old_names else ['RoofUVScale'])
    ins = []
    for n in new_names:
        ci = unreal.CustomInput(); ci.set_editor_property('input_name', n); ins.append(ci)
    px.set_editor_property('inputs', ins)
    px.set_editor_property('code', code)
    for n, src in old_src.items():
        if src: lib.connect_material_expressions(src, "", px, n)
    e = byp.get('RoofUVScale')
    if not e:
        ref = byp.get('TexSize')
        x = ref.get_editor_property('material_expression_editor_x') if ref else px.get_editor_property('material_expression_editor_x') - 400
        y = (ref.get_editor_property('material_expression_editor_y') + 80) if ref else px.get_editor_property('material_expression_editor_y')
        e = lib.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, x, y)
        e.set_editor_property('parameter_name', 'RoofUVScale')
    e.set_editor_property('default_value', 1.0)
    e.set_editor_property('group', 'Tiles')
    e.set_editor_property('desc', 'Multiplies the roof tile UVs (ordinary roof and mansard top only). 0.5 = tiles twice as big (half the pixel density), 1 = as exported.') if hasattr(e, 'desc') else None
    lib.connect_material_expressions(e, "", px, 'RoofUVScale')
    lib.recompile_material(mat)
    after = dict(zip([str(i.get_editor_property('input_name')) for i in px.get_editor_property('inputs')], lib.get_inputs_for_material_expression(mat, px)))
    log("inputs after: %s" % {k: (v.get_name() if v else None) for k, v in after.items()})
    missing = [k for k, v in old_src.items() if v and not after.get(k)]
    log("lost connections: %s" % missing)
    log("code has RoofUVScale: %s" % ("UV0 * RoofUVScale" in px.get_editor_property('code')))
    log("recompiled (not saved)")
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
