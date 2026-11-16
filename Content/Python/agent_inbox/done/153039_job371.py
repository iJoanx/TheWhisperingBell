import unreal
out = []
MEL = unreal.MaterialEditingLibrary
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
try:
    m = unreal.load_asset('/Game/Houses/M_Houses_Master')
    seen, stack, cust = set(), [MEL.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR)], None
    while stack:
        e = stack.pop()
        if e is None or e.get_path_name() in seen: continue
        seen.add(e.get_path_name())
        if e.get_class().get_name() == 'MaterialExpressionCustom': cust = e; break
        stack += list(MEL.get_inputs_for_material_expression(m, e))
    open(D + "houses_custom_current371.hlsl", "w").write(str(cust.get_editor_property('code')))
    ins = [str(i.get_editor_property('input_name')) for i in cust.get_editor_property('inputs')]
    out.append("inputs: %s" % ins)
    # what feeds each input
    src = MEL.get_inputs_for_material_expression(m, cust)
    for n, s in zip(ins, src):
        d = s.get_class().get_name() if s else None
        extra = ''
        try: extra = ' %s=%s' % (s.get_editor_property('parameter_name'), s.get_editor_property('default_value'))
        except Exception: pass
        out.append("  %s <- %s%s" % (n, d, extra))
    # instances of this material and their overrides
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    mis = ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'MaterialInstanceConstant'))
    for a in mis:
        mi = a.get_asset()
        try:
            if mi.get_editor_property('parent') and mi.get_editor_property('parent').get_path_name().startswith('/Game/Houses/M_Houses_Master'):
                sp = [(str(p.parameter_info.name), p.parameter_value) for p in mi.get_editor_property('scalar_parameter_values')]
                out.append("INSTANCE %s overrides %s" % (mi.get_path_name(), sp))
        except Exception as e: pass
except Exception:
    import traceback; out.append(traceback.format_exc()[-1200:])
open(D + "dump371.txt", "w").write("\n".join(out))
