import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump468.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    N = unreal.PropertyAccessChangeNotifyMode.ALWAYS
    for bsp, idle_n, fw_n in (('/Game/Characters/Hope/Animations/BS_Hope_Swim', 'Hope_Swim_Idle', 'Hope_Swim_Fw'),
                              ('/Game/Characters/Golkosh/Animations/BS_GK_Swim', 'GK_Swim_Idle', 'GK_Swim_Fw')):
        bs = unreal.load_asset(bsp); bs.modify()
        base = bsp.rsplit('/', 1)[0]
        idle = unreal.load_asset(base + '/' + idle_n); fw = unreal.load_asset(base + '/' + fw_n)
        samples = []
        for anim, x, rate in ((idle, 0.0, 1.0), (fw, 0.2, 0.5), (fw, 1.0, 0.65), (fw, 2.0, 1.1), (fw, 3.0, 1.7)):
            s = unreal.BlendSample(); s.set_editor_property('animation', anim); s.set_editor_property('sample_value', unreal.Vector(x, 0, 0)); s.set_editor_property('rate_scale', rate)
            samples.append(s)
        # finer grid so the sample at 0.2 sits on its own grid point
        params = list(bs.get_editor_property('blend_parameters'))
        p0 = params[0]; p0.set_editor_property('grid_num', 15); params[0] = p0
        bs.set_editor_property('blend_parameters', params, N)
        bs.set_editor_property('sample_data', samples, N)
        # ease the speed input a little
        try:
            ip = list(bs.get_editor_property('interpolation_param'))
            i0 = ip[0]; i0.set_editor_property('interpolation_time', 0.2); ip[0] = i0
            bs.set_editor_property('interpolation_param', ip, N)
        except Exception as e: log("smoothing n/a: " + str(e)[:100])
        log("%s: %s" % (bsp.split('/')[-1], [(round(s.get_editor_property('sample_value').x, 2), round(s.get_editor_property('rate_scale'), 2)) for s in bs.get_editor_property('sample_data')]))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
