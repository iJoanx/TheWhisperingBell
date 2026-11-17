import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump443.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    bs = unreal.load_asset('/Game/Characters/Hope/Animations/BS_Hope_Swim')
    log("skeleton %s" % bs.get_editor_property('skeleton').get_path_name())
    log("dirty before: %s" % unreal.EditorAssetLibrary.is_asset_dirty if False else "")
    sd = list(bs.get_editor_property('sample_data'))
    log("samples: " + str([(s.get_editor_property('animation').get_name() if s.get_editor_property('animation') else None, s.get_editor_property('sample_value').x, s.get_editor_property('rate_scale')) for s in sd]))
    try: log("is_valid flags: " + str([s.get_editor_property('b_is_valid') for s in sd]))
    except Exception as e: log("no validity flag: " + str(e)[:80])
    bs.modify()
    N = unreal.PropertyAccessChangeNotifyMode.ALWAYS
    params = list(bs.get_editor_property('blend_parameters'))
    bs.set_editor_property('blend_parameters', params, N)
    bs.set_editor_property('sample_data', sd, N)
    log("re-set with ALWAYS notify (forces the blend space to rebuild its grid)")
    try: log("is_valid flags after: " + str([s.get_editor_property('b_is_valid') for s in bs.get_editor_property('sample_data')]))
    except Exception: pass
    for p in ('interpolation_param', 'b_interpolate_using_grid', 'axis_to_scale_animation'):
        try: log("%s = %s" % (p, bs.get_editor_property(p)))
        except Exception: pass
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
