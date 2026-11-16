import unreal
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
try:
    cr = unreal.load_asset('/Game/Characters/Mannequins/Rigs/CR_Mannequin_FootIK')
    g = cr.get_default_model()
    ctl = cr.get_controller(g)
    n = g.find_node_by_name('SpringInterp')
    before = {p.get_name(): p.get_default_value() for p in n.get_pins() if p.get_name() in ('Strength', 'CriticalDamping')}
    ok = ctl.set_pin_default_value('SpringInterp.Strength', '25.000000', False, True, False, True)
    after = {p.get_name(): p.get_default_value() for p in n.get_pins() if p.get_name() in ('Strength', 'CriticalDamping')}
    out.append("spring before %s -> after %s (set ok %s)" % (before, after, ok))
    try: cr.recompile_vm(); out.append("recompiled")
    except Exception as e:
        try: unreal.ControlRigBlueprintLibrary.recompile_vm(cr); out.append("recompiled (lib)")
        except Exception as e2: out.append("recompile err %s / %s" % (str(e)[:100], str(e2)[:100]))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump383.txt", "w", encoding="utf-8").write("\n".join(out))
