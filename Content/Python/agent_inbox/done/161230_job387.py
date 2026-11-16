import unreal
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
try:
    cr = unreal.load_asset('/Game/Characters/Mannequins/Rigs/CR_Mannequin_FootIK')
    g = cr.get_default_model()
    c = cr.get_controller(g)
    for n in ('FootAlpha_VariableNode_2', 'FootAlpha_VariableNode_3', 'IKAlpha_VariableNode_2', 'IKAlpha_VariableNode_3',
              'PelvisLimit', 'FootLimit_VariableNode', 'FootLimit_VariableNode_8'):
        out.append("remove %s: %s" % (n, c.remove_node_by_name(n, True, False)))
    for a, b in (('VariableNode_2.Value', 'ModifyTransforms.ItemToModify.0.Transform.Translation.Z'),
                 ('VariableNode_3.Value', 'ModifyTransforms_1.ItemToModify.0.Transform.Translation.Z'),
                 ('Multiply.Result', 'VariableNode_4.Value'),
                 ('FootTrace.Hit Location.Z', 'VariableNode.Value'),
                 ('FootTrace_1.Hit Location.Z', 'VariableNode_8.Value')):
        out.append("relink %s -> %s: %s" % (a, b, c.add_link(a, b, True, False)))
    sp = [p.get_default_value() for p in g.find_node_by_name('SpringInterp').get_pins() if p.get_name() == 'Strength']
    out.append("spring strength %s; nodes now %d (was 44)" % (sp, len(g.get_nodes())))
    cr.recompile_vm()
    out.append("recompiled (not saved)")
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump387.txt", "w", encoding="utf-8").write("\n".join(out))
