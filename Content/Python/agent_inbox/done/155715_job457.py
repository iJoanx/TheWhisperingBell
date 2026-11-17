import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump457.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    log("component class: %s" % hasattr(unreal, 'TWBWaterFoamComponent'))
    mel = unreal.MaterialEditingLibrary; eal = unreal.EditorAssetLibrary
    MP = '/Game/Water/M_WaterFoam'
    if eal.does_asset_exist(MP):
        mat = unreal.load_asset(MP); log("M_WaterFoam exists, rebuilding graph")
        mel.delete_all_material_expressions(mat)
    else:
        mat = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_WaterFoam', '/Game/Water', unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    mat.set_editor_property('translucency_lighting_mode', unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    try: mat.set_editor_property('cast_ray_traced_shadows', False)
    except Exception: pass
    def mk(cls, x, y): return mel.create_material_expression(mat, cls, x, y)
    def sp(name, v, x, y, grp='Foam'):
        e = mk(unreal.MaterialExpressionScalarParameter, x, y); e.set_editor_property('parameter_name', name); e.set_editor_property('default_value', v); e.set_editor_property('group', grp); return e
    # inputs
    wp = mk(unreal.MaterialExpressionWorldPosition, -1400, -300)
    op = mk(unreal.MaterialExpressionObjectPositionWS, -1400, -220)
    orad = mk(unreal.MaterialExpressionObjectRadius, -1400, -150)
    tm = mk(unreal.MaterialExpressionTime, -1400, -80)
    cd = mk(unreal.MaterialExpressionSceneTexture, -1400, 0); cd.set_editor_property('scene_texture_id', unreal.SceneTextureId.PPI_CUSTOM_DEPTH)
    pd = mk(unreal.MaterialExpressionPixelDepth, -1400, 100)
    # driven by the component
    amt = sp('FoamAmount', 1.0, -1400, 170, 'Driven by component')
    spd = sp('FoamSpeed', 0.0, -1400, 240, 'Driven by component')
    dirp = mk(unreal.MaterialExpressionVectorParameter, -1400, 310); dirp.set_editor_property('parameter_name', 'FoamDir'); dirp.set_editor_property('group', 'Driven by component'); dirp.set_editor_property('default_value', unreal.LinearColor(1, 0, 0, 0))
    # look
    params = [('FoamInner', 0.15), ('FoamOuter', 0.85), ('NoiseScale', 60.0), ('Wobble', 0.35), ('Clump', 0.35), ('Softness', 0.35), ('FoamStrength', 0.9),
              ('WakeStretch', 1.5), ('LineWidth', 4.0), ('LineStrength', 1.0), ('HugDepth', 25.0), ('HugStrength', 0.8), ('DriftSpeed', 1.0)]
    pex = {n: sp(n, v, -1400, 400 + i * 65) for i, (n, v) in enumerate(params)}
    cu = mk(unreal.MaterialExpressionCustom, -700, 0)
    cu.set_editor_property('description', 'WaterFoam')
    cu.set_editor_property('output_type', unreal.CustomMaterialOutputType.CMOT_FLOAT1)
    cu.set_editor_property('code', r'''// Foam around a character on a plane at the waterline. Returns opacity 0..1.
float R = max(ORad / 1.41421, 1.0);                      // plane half-size (cm)
float2 rel = (W.xy - O.xy) / R;                           // -1..1 across the plane
float2 dir = Dir.xy;
float dl = length(dir);
dir = dl > 0.001 ? dir / dl : float2(0, 0);
// wake: stretch the foam out behind when moving
float along = dot(rel, dir);
float2 perp = rel - dir * along;
along = along < 0 ? along / (1.0 + Speed * WakeStretch) : along * (1.0 + Speed * 0.5);
float rr = length(perp + dir * along);
// two layers of drifting value noise (fbm, 3 octaves each)
float n1 = 0, n2 = 0;
{
    float2 p = W.xy / max(NoiseScale, 1.0) + float2(T * 0.05, T * 0.03) * Drift;
    float amp = 0.5;
    for (int i = 0; i < 3; i++)
    {
        float2 ip = floor(p); float2 fp = frac(p); float2 u = fp * fp * (3.0 - 2.0 * fp);
        float a = frac(sin(dot(ip, float2(127.1, 311.7))) * 43758.5453);
        float b = frac(sin(dot(ip + float2(1, 0), float2(127.1, 311.7))) * 43758.5453);
        float c = frac(sin(dot(ip + float2(0, 1), float2(127.1, 311.7))) * 43758.5453);
        float d = frac(sin(dot(ip + float2(1, 1), float2(127.1, 311.7))) * 43758.5453);
        n1 += amp * lerp(lerp(a, b, u.x), lerp(c, d, u.x), u.y);
        p = p * 2.03 + 17.1; amp *= 0.5;
    }
    p = W.xy / max(NoiseScale * 0.45, 1.0) - float2(T * 0.04, -T * 0.06) * Drift;
    amp = 0.5;
    for (int j = 0; j < 3; j++)
    {
        float2 ip = floor(p); float2 fp = frac(p); float2 u = fp * fp * (3.0 - 2.0 * fp);
        float a = frac(sin(dot(ip, float2(269.5, 183.3))) * 43758.5453);
        float b = frac(sin(dot(ip + float2(1, 0), float2(269.5, 183.3))) * 43758.5453);
        float c = frac(sin(dot(ip + float2(0, 1), float2(269.5, 183.3))) * 43758.5453);
        float d = frac(sin(dot(ip + float2(1, 1), float2(269.5, 183.3))) * 43758.5453);
        n2 += amp * lerp(lerp(a, b, u.x), lerp(c, d, u.x), u.y);
        p = p * 2.07 + 31.7; amp *= 0.5;
    }
}
float n = saturate((n1 * 0.6 + n2 * 0.4) * 1.15);
// soft, lumpy falloff from the body outwards, then clumped
float radial = 1.0 - smoothstep(Inner, Outer, rr + (n - 0.5) * Wobble);
float foam = saturate((radial * (0.55 + n * 0.9) - Clump) / max(1.0 - Clump, 0.01));
foam = smoothstep(0.0, max(Softness, 0.001), foam) * FoamStrength;
// contact line where this plane cuts the body (body is in Custom Depth), and denser foam just above a submerged body
float diff = CD - PD;
float line = (1.0 - saturate(abs(diff) / max(LineWidth, 0.1))) * (0.7 + 0.3 * n) * LineStrength;
float hug = diff > 0 ? (1.0 - saturate(diff / max(HugDepth, 0.1))) * HugStrength * (0.4 + 0.6 * n) : 0;
return saturate(max(foam, max(line, hug))) * Amount;''')
    names = ['W', 'O', 'ORad', 'T', 'CD', 'PD', 'Amount', 'Speed', 'Dir', 'Inner', 'Outer', 'NoiseScale', 'Wobble', 'Clump', 'Softness', 'FoamStrength',
             'WakeStretch', 'LineWidth', 'LineStrength', 'HugDepth', 'HugStrength', 'Drift']
    ins = []
    for n in names:
        ci = unreal.CustomInput(); ci.set_editor_property('input_name', n); ins.append(ci)
    cu.set_editor_property('inputs', ins)
    src = {'W': wp, 'O': op, 'ORad': orad, 'T': tm, 'CD': cd, 'PD': pd, 'Amount': amt, 'Speed': spd, 'Dir': dirp,
           'Inner': pex['FoamInner'], 'Outer': pex['FoamOuter'], 'NoiseScale': pex['NoiseScale'], 'Wobble': pex['Wobble'], 'Clump': pex['Clump'],
           'Softness': pex['Softness'], 'FoamStrength': pex['FoamStrength'], 'WakeStretch': pex['WakeStretch'], 'LineWidth': pex['LineWidth'],
           'LineStrength': pex['LineStrength'], 'HugDepth': pex['HugDepth'], 'HugStrength': pex['HugStrength'], 'Drift': pex['DriftSpeed']}
    for n in names:
        if not mel.connect_material_expressions(src[n], '', cu, n): log("connect fail " + n)
    col = mk(unreal.MaterialExpressionVectorParameter, -300, -200); col.set_editor_property('parameter_name', 'FoamColor'); col.set_editor_property('group', 'Foam')
    col.set_editor_property('default_value', unreal.LinearColor(0.95, 0.97, 1.0, 1))
    rough = sp('FoamRoughness', 0.8, -300, -80)
    mel.connect_material_property(col, '', unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(rough, '', unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(cu, '', unreal.MaterialProperty.MP_OPACITY)
    mel.recompile_material(mat); log("M_WaterFoam built (not saved)")

    # characters: foam component + custom depth
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib = unreal.SubobjectDataBlueprintFunctionLibrary
    plane = unreal.load_asset('/Engine/BasicShapes/Plane')
    for gp, radius in (('/Game/ThirdPerson/Blueprints/CBP_PC_Hope', 110.0), ('/Game/ThirdPerson/Blueprints/CBP_PC_GolKosh', 135.0)):
        bp = unreal.load_asset(gp)
        handles = sub.k2_gather_subobject_data_for_blueprint(bp)
        existing = [hd for hd in handles if isinstance(lib.get_object(lib.get_data(hd)), unreal.TWBWaterFoamComponent)]
        if existing:
            comp = lib.get_object(lib.get_data(existing[0])); log("%s: foam component exists" % gp.split('/')[-1])
        else:
            root = handles[0]
            p = unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.TWBWaterFoamComponent, blueprint_context=bp)
            nh, fail = sub.add_new_subobject(p)
            if not fail.is_empty(): log("add fail: " + str(fail))
            try: sub.rename_subobject(nh, unreal.Text('WaterFoam'))
            except Exception as e: log("rename: " + str(e)[:80])
            comp = lib.get_object(lib.get_data(nh))
        comp.set_editor_property('static_mesh', plane)
        comp.set_material(0, mat)
        comp.set_editor_property('foam_radius', radius)
        cdo = unreal.get_default_object(unreal.load_object(None, gp + '.' + gp.split('/')[-1] + '_C'))
        mesh = cdo.get_editor_property('mesh'); mesh.modify()
        mesh.set_editor_property('render_custom_depth', True)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        cdo = unreal.get_default_object(unreal.load_object(None, gp + '.' + gp.split('/')[-1] + '_C'))
        log("%s: foam radius %s, custom depth %s (not saved)" % (gp.split('/')[-1], radius, cdo.get_editor_property('mesh').get_editor_property('render_custom_depth')))
except Exception:
    import traceback; log(traceback.format_exc()[-1800:])
print("ok")
