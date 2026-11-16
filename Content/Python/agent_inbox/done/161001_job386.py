import unreal
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
PELVIS_MIN, PELVIS_MAX = -12.0, 5.0      # how far the pelvis may drop / rise (cm)
FOOT_MIN, FOOT_MAX = -45.0, 40.0         # how far a foot target may go down / up (cm)
try:
    cr = unreal.load_asset('/Game/Characters/Mannequins/Rigs/CR_Mannequin_FootIK')
    g = cr.get_default_model()
    c = cr.get_controller(g)
    def pos(name, dx=0, dy=0):
        p = g.find_node_by_name(name).get_position(); return unreal.Vector2D(p.x + dx, p.y + dy)
    mul_struct = g.find_node_by_name('Multiply').get_script_struct().get_path_name() if hasattr(g.find_node_by_name('Multiply'), 'get_script_struct') else '/Script/RigVM.RigVMFunction_MathFloatMul'
    out.append("multiply struct: %s" % mul_struct)
    def unit(struct, at, name):
        n = c.add_unit_node_from_struct_path(struct, 'Execute', at, name, True, False)
        return n.get_name() if n else None
    def link(a, b): return c.add_link(a, b, True, False)
    def brk(a, b): return c.break_link(a, b, True, False)
    # ---- fix 1: scale both foot offsets by IKAlpha (the pelvis already is)
    for getn, mod in (('VariableNode_2', 'ModifyTransforms'), ('VariableNode_3', 'ModifyTransforms_1')):
        dst = mod + '.ItemToModify.0.Transform.Translation.Z'
        b = brk(getn + '.Value', dst)
        m = unit(mul_struct, pos(getn, 200, 0), 'FootAlpha_' + getn)
        a = c.add_variable_node('IKAlpha', 'float', None, True, '', pos(getn, 0, 80), 'IKAlpha_' + getn, True, False)
        ok = [link(getn + '.Value', m + '.A'), link(a.get_name() + '.Value', m + '.B'), link(m + '.Result', dst)]
        out.append("fix1 %s: unlinked %s, multiply %s, links %s" % (mod, b, m, ok))
    # ---- fix 3a: limit the pelvis drop / rise
    clamp = '/Script/RigVM.RigVMFunction_MathFloatClamp'
    b = brk('Multiply.Result', 'VariableNode_4.Value')
    cl = unit(clamp, pos('Multiply', 220, 0), 'PelvisLimit')
    c.set_pin_default_value(cl + '.Minimum', str(PELVIS_MIN), False, True, False, False)
    c.set_pin_default_value(cl + '.Maximum', str(PELVIS_MAX), False, True, False, False)
    out.append("fix3 pelvis: unlinked %s, clamp %s, links %s" % (b, cl, [link('Multiply.Result', cl + '.Value'), link(cl + '.Result', 'VariableNode_4.Value')]))
    # ---- fix 3b: limit how high / low a foot target can go
    for tr, setn in (('FootTrace', 'VariableNode'), ('FootTrace_1', 'VariableNode_8')):
        b = brk(tr + '.Hit Location.Z', setn + '.Value')
        cl = unit(clamp, pos(setn, 0, 120), 'FootLimit_' + setn)
        c.set_pin_default_value(cl + '.Minimum', str(FOOT_MIN), False, True, False, False)
        c.set_pin_default_value(cl + '.Maximum', str(FOOT_MAX), False, True, False, False)
        out.append("fix3 %s: unlinked %s, clamp %s, links %s" % (setn, b, cl, [link(tr + '.Hit Location.Z', cl + '.Value'), link(cl + '.Result', setn + '.Value')]))
    cr.recompile_vm()
    out.append("recompiled (not saved)")
    for l in g.get_links():
        s, t = l.get_source_pin().get_pin_path(), l.get_target_pin().get_pin_path()
        if any(k in s + t for k in ('FootAlpha', 'IKAlpha_', 'PelvisLimit', 'FootLimit')): out.append("  link %s -> %s" % (s, t))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump386.txt", "w", encoding="utf-8").write("\n".join(out))
