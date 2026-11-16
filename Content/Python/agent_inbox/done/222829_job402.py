import unreal
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
F = '/Game/Animations/Mixamo/Swimming'
try:
    tread = unreal.load_asset(F + '/Treading_Water1'); swim = unreal.load_asset(F + '/Swimming1')
    skel = tread.get_editor_property('skeleton')
    for a in (tread, swim):
        a.set_editor_property('enable_root_motion', False)
        try: a.set_editor_property('force_root_lock', True)
        except Exception as e: out.append("root lock " + str(e)[:80])
    if unreal.EditorAssetLibrary.does_asset_exist(F + '/BS_Swim'):
        bs = unreal.load_asset(F + '/BS_Swim')
    else:
        fac = unreal.BlendSpaceFactory1D()
        fac.set_editor_property('target_skeleton', skel)
        bs = unreal.AssetToolsHelpers.get_asset_tools().create_asset('BS_Swim', F, unreal.BlendSpace1D, fac)
    params = list(bs.get_editor_property('blend_parameters'))
    p0 = params[0]
    p0.set_editor_property('display_name', 'SwimAlpha'); p0.set_editor_property('min', 0.0); p0.set_editor_property('max', 1.0); p0.set_editor_property('grid_num', 4)
    params[0] = p0
    bs.set_editor_property('blend_parameters', params)
    samples = []
    for anim, x in ((tread, 0.0), (swim, 1.0)):
        s = unreal.BlendSample()
        s.set_editor_property('animation', anim)
        s.set_editor_property('sample_value', unreal.Vector(x, 0, 0))
        try: s.set_editor_property('rate_scale', 1.0)
        except Exception: pass
        samples.append(s)
    bs.set_editor_property('sample_data', samples)
    try: bs.modify()
    except Exception: pass
    out.append("BS_Swim samples: %s" % [(str(s.get_editor_property('animation').get_name()), s.get_editor_property('sample_value').x) for s in bs.get_editor_property('sample_data')])
    out.append("axis: %s" % [(str(p.get_editor_property('display_name')), p.get_editor_property('min'), p.get_editor_property('max')) for p in bs.get_editor_property('blend_parameters')])
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump402.txt", "w", encoding="utf-8").write("\n".join(out))
