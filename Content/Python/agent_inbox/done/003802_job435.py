import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump435.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    mel = unreal.MaterialEditingLibrary
    mat = unreal.load_asset('/Game/Level/Streets/Materials/M_Master_Water')
    ex = [e for e in unreal.ObjectIterator(unreal.MaterialExpression) if e.get_outer() == mat]
    log("expressions now: %d" % len(ex))
    if any(isinstance(e, unreal.MaterialExpressionCustom) and e.get_editor_property('description') == 'ContactLine' for e in ex):
        log("ContactLine already present - nothing added")
    else:
        xs = [e.get_editor_property('material_expression_editor_x') for e in ex]; ys = [e.get_editor_property('material_expression_editor_y') for e in ex]
        X, Y = min(xs) - 1200, max(ys) + 400   # bottom-left corner, clear of the existing graph
        def mk(cls, dx, dy): return mel.create_material_expression(mat, cls, X + dx, Y + dy)
        def sp(name, v, dx, dy):
            e = mk(unreal.MaterialExpressionScalarParameter, dx, dy)
            e.set_editor_property('parameter_name', name); e.set_editor_property('default_value', v); e.set_editor_property('group', 'Contact Line')
            return e
        sdw = mk(unreal.MaterialExpressionSceneDepthWithoutWater, 0, 0)
        pd = mk(unreal.MaterialExpressionPixelDepth, 0, 120)
        sub = mk(unreal.MaterialExpressionSubtract, 250, 40)
        mel.connect_material_expressions(sdw, '', sub, 'A'); mel.connect_material_expressions(pd, '', sub, 'B')
        tm = mk(unreal.MaterialExpressionTime, 250, 160)
        rip = sp('ContactRippleInput', 0.5, 250, 230)   # stand-in for a ripple/noise texture value
        params = [('ContactWidth', 40.0), ('ContactRingFreq', 0.4), ('ContactRingSpeed', 8.0), ('ContactRingAmount', 0.0),
                  ('ContactBreakup', 0.35), ('ContactIntensity', 1.0), ('ContactSharpness', 10.0), ('ContactJitter', 6.0)]
        pex = [sp(n, v, 250, 310 + i * 70) for i, (n, v) in enumerate(params)]
        cu = mk(unreal.MaterialExpressionCustom, 650, 150)
        cu.set_editor_property('description', 'ContactLine')
        cu.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT1)
        cu.set_editor_property('code', '''// Contact band: bright where the water is thin (shores, walls, legs). 0..1 out.
// Thickness = SceneDepthWithoutWater - PixelDepth (Single Layer Water only).
// Ripple: plug a 0..1 ripple/noise texture value in to break the band up (Jitter / Breakup).
// RingAmount > 0 adds rings moving outward (Freq / Speed / Sharpness).
float t = max(Thickness, 0.0) + (Ripple - 0.5) * Jitter;
float edge = 1.0 - saturate(t / max(Width, 0.01));
edge *= edge;
float s = 0.5 + 0.5 * sin(t * Freq - T * Speed);
float rings = lerp(1.0, pow(s, Sharpness), RingAmount);
float brk = lerp(1.0, saturate(Ripple * 2.0), Breakup);
return saturate(edge * rings * brk * Intensity);''')
        names = ['Thickness', 'T', 'Ripple', 'Width', 'Freq', 'Speed', 'RingAmount', 'Breakup', 'Intensity', 'Sharpness', 'Jitter']
        ins = []
        for n in names:
            ci = unreal.CustomInput(); ci.set_editor_property('input_name', n); ins.append(ci)
        cu.set_editor_property('inputs', ins)
        src = {'Thickness': sub, 'T': tm, 'Ripple': rip}
        pm = dict(zip([p[0] for p in params], pex))
        src.update({'Width': pm['ContactWidth'], 'Freq': pm['ContactRingFreq'], 'Speed': pm['ContactRingSpeed'], 'RingAmount': pm['ContactRingAmount'],
                    'Breakup': pm['ContactBreakup'], 'Intensity': pm['ContactIntensity'], 'Sharpness': pm['ContactSharpness'], 'Jitter': pm['ContactJitter']})
        for n in names: mel.connect_material_expressions(src[n], '', cu, n)
        # ready-made white emissive, exposure independent (not connected to the material outputs)
        cc = mk(unreal.MaterialExpressionVectorParameter, 650, 450)
        cc.set_editor_property('parameter_name', 'ContactColor'); cc.set_editor_property('group', 'Contact Line'); cc.set_editor_property('default_value', unreal.LinearColor(1, 1, 1, 1))
        ce = sp('ContactEmissive', 1.0, 650, 600)
        ea = mk(unreal.MaterialExpressionEyeAdaptationInverse, 650, 680)
        m1 = mk(unreal.MaterialExpressionMultiply, 950, 200); mel.connect_material_expressions(cu, '', m1, 'A'); mel.connect_material_expressions(cc, '', m1, 'B')
        m2 = mk(unreal.MaterialExpressionMultiply, 1100, 260); mel.connect_material_expressions(m1, '', m2, 'A'); mel.connect_material_expressions(ce, '', m2, 'B')
        m3 = mk(unreal.MaterialExpressionMultiply, 1250, 320); mel.connect_material_expressions(m2, '', m3, 'A'); mel.connect_material_expressions(ea, '', m3, 'B')
        mel.recompile_material(mat)
        log("ContactLine group added at (%d,%d), not connected to any output (not saved)" % (X, Y))
    # --- Hope_Swim lookup (read only) ---
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    flt = unreal.ARFilter(recursive_paths=True, package_paths=['/Game'])
    for a in ar.get_assets(flt):
        if 'hope_swim' in str(a.asset_name).lower():
            log("Hope_Swim: %s [%s] skeleton=%s" % (a.package_name, a.asset_class_path.asset_name, a.get_tag_value('Skeleton')))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
