import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
def dump(): open(D + "dump406.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for rp in ('/Game/Characters/Mannequins/Rigs/CR_Mannequin_BasicFootIK', '/Game/Animations/Western_Mocap/Demo/Mannequins/Rigs/CR_Mannequin_BasicFootIK'):
        refs = ar.get_referencers(rp, unreal.AssetRegistryDependencyOptions())
        out.append(rp + " used by " + str([str(r) for r in refs]))
    cr = unreal.load_asset('/Game/Characters/Mannequins/Rigs/CR_Mannequin_BasicFootIK')
    m = cr.get_model()
    for n in m.get_nodes():
        if isinstance(n, unreal.RigVMVariableNode):
            out.append("%s var=%s getter=%s" % (n.get_name(), n.get_variable_name(), n.is_getter()))
    # water materials
    for mp in ('/Game/Level/Streets/Materials/M_Master_Water', '/Game/Level/Streets/Materials/M_Master_Water_Simple', '/Game/Sewers/Materials/M_SewerWaterFlowV2', '/Game/Water/M_SewerWaterFlow_SLW'):
        mat = unreal.load_asset(mp)
        out.append("=== %s blend=%s shading=%s refr=%s" % (mp, mat.get_editor_property('blend_mode'), mat.get_editor_property('shading_model'), mat.get_editor_property('translucency_lighting_mode')))
        mel = unreal.MaterialEditingLibrary
        for f, fn in ((mel.get_scalar_parameter_names, 'S'), (mel.get_vector_parameter_names, 'V'), (mel.get_texture_parameter_names, 'T')):
            for pn in f(mat):
                try:
                    v = {'S': mel.get_material_default_scalar_parameter_value, 'V': mel.get_material_default_vector_parameter_value, 'T': mel.get_material_default_texture_parameter_value}[fn](mat, pn)
                except Exception: v = '?'
                out.append("  %s %s = %s" % (fn, pn, v))
        refs = ar.get_referencers(mp.rsplit('/',1)[0] + '/' + mp.rsplit('/',1)[1], unreal.AssetRegistryDependencyOptions())
        out.append("  refs " + str([str(r) for r in refs])[:600])
except Exception:
    import traceback; out.append(traceback.format_exc()[-1800:])
dump(); print("ok")
