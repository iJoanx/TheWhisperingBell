import unreal
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
try:
    cr = unreal.load_asset('/Game/Characters/Mannequins/Rigs/CR_Mannequin_FootIK')
    out.append("class %s" % cr.get_class().get_name())
    models = []
    try: models = list(cr.get_all_models())
    except Exception as e: out.append("get_all_models err %s" % str(e)[:150]); models = [cr.get_default_model()]
    for g in models:
        out.append("##### GRAPH %s (%d nodes)" % (g.get_node_path() if hasattr(g, 'get_node_path') else g.get_name(), len(g.get_nodes())))
        for n in g.get_nodes():
            title = n.get_node_title()
            vals = []
            def walk(p, depth=0):
                if p.get_direction() in (unreal.RigVMPinDirection.INPUT, unreal.RigVMPinDirection.VISIBLE, unreal.RigVMPinDirection.IO):
                    sub = p.get_sub_pins()
                    if not sub or p.is_struct() is False:
                        dv = p.get_default_value()
                        if dv not in ('', '()', 'None') and not p.get_links():
                            vals.append("%s=%s" % (p.get_name(), dv[:80]))
            for p in n.get_pins(): walk(p)
            out.append("  [%s] %s  %s" % (n.get_name(), title, "; ".join(vals)[:600]))
        for l in g.get_links():
            out.append("    link %s -> %s" % (l.get_source_pin().get_pin_path(), l.get_target_pin().get_pin_path()))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump382.txt", "w", encoding="utf-8").write("\n".join(out))
