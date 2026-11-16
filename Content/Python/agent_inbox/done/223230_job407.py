import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
def dump(): open(D + "dump407.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    # --- 1) stairs fix on CR_Mannequin_BasicFootIK (Gol'kosh, PC_Hope, Manny) ---
    cr = unreal.load_asset('/Game/Characters/Mannequins/Rigs/CR_Mannequin_BasicFootIK')
    c = cr.get_controller_by_name('RigVMModel')
    m = cr.get_model()
    names = [n.get_name() for n in m.get_nodes()]
    def clamp(name, src, dst, lo, hi, x, y):
        if name in names: out.append(name + " exists"); return
        c.break_link(src, dst)
        n = c.add_unit_node_from_struct_path('/Script/RigVM.RigVMFunction_MathFloatClamp', 'Execute', unreal.Vector2D(x, y), name)
        nm = n.get_name()
        c.set_pin_default_value(nm + '.Minimum', str(lo)); c.set_pin_default_value(nm + '.Maximum', str(hi))
        c.add_link(src, nm + '.Value'); c.add_link(nm + '.Result', dst)
        out.append("clamp %s %s..%s on %s" % (nm, lo, hi, dst))
    clamp('FootLimit_L', 'FootTrace.Offset.Z', 'VariableNode.Value', -45, 40, 600, -200)
    clamp('FootLimit_R', 'FootTrace_1.Offset.Z', 'VariableNode_8.Value', -45, 40, 900, -200)
    clamp('PelvisLimit', 'If_DISPATCH_RigVMDispatch_If.Result', 'VariableNode_4.Value', -12, 5, 600, 400)
    cr.recompile_vm(); out.append("rig recompiled (not saved)")
    # --- 2) inspect ABP_PC_Golkosh for the swim setup ---
    P = '/Game/Characters/Golkosh/Blueprints/ABP_PC_Golkosh.ABP_PC_Golkosh'
    abp = unreal.load_asset(P)
    try: out.append("skeleton " + str(abp.get_editor_property('target_skeleton').get_path_name()))
    except Exception as e: out.append("skel err " + str(e)[:120])
    out.append("=== AG"); out.append(str(dumpnodes(P + ':AnimGraph'))[:3000])
    try: out.append("=== EG"); out.append(call('read_graph_dsl', {'graph': {'refPath': P + ':EventGraph'}}).get('code', '')[:4000])
    except Exception as e: out.append("dsl err " + str(e)[:200])
    # --- 3) water material instances ---
    for mi in ('/Game/Sewers/Materials/MI_SewerWaterV2_Opaque', '/Game/Water/MI_SewerWater_Underside', '/Game/Level/Streets/Materials/M_Master_Water_Inst', '/Game/Level/Streets/Materials/MI_Water_Simple_01', '/Game/Level/Streets/Materials/MI_Water_Simple_05'):
        a = unreal.load_asset(mi)
        if not a: out.append("missing " + mi); continue
        out.append("=== %s parent=%s" % (mi, a.get_editor_property('parent').get_path_name()))
        for p in a.get_editor_property('scalar_parameter_values'): out.append("  S %s=%s" % (p.parameter_info.name, p.parameter_value))
        for p in a.get_editor_property('vector_parameter_values'): out.append("  V %s=%s" % (p.parameter_info.name, p.parameter_value))
    # which water MIs are on loaded level actors
    used = {}
    for act in unreal.EditorLevelLibrary.get_all_level_actors():
        for comp in act.get_components_by_class(unreal.MeshComponent):
            for mt in comp.get_materials():
                if mt and 'ater' in mt.get_name() and 'Material' != mt.get_name()[:8]:
                    used.setdefault(mt.get_path_name(), []).append(act.get_actor_label())
    for k, v in used.items(): out.append("USED %s by %d e.g. %s" % (k, len(v), v[:3]))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1800:])
dump(); print("ok")
