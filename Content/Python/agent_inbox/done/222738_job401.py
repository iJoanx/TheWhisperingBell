import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
P = '/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed1.ABP_Unarmed1'
ag = P + ':AnimGraph'
try:
    for q in ('Blend Poses', 'Blendspace', 'Sequence Player', 'Animation|Blends', 'Animation|Asset', 'Layered blend'):
        r = types(ag, q)
        out.append("TYPES %s: %s" % (q, [c.get('type_id') if isinstance(c, dict) else c for c in r if 'Casting' not in (c.get('type_id') if isinstance(c, dict) else c)][:30]))
    # Gol'kosh: which ABP / control rig
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'Blueprint')):
        p = str(a.package_name)
        if 'olkosh' in p.lower() or 'golk' in p.lower(): out.append("BP " + p)
    for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'AnimBlueprint')):
        p = str(a.package_name)
        if 'olk' in p.lower(): out.append("ABP " + p)
    for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/ControlRigDeveloper', 'ControlRigBlueprint')):
        out.append("CR " + str(a.package_name))
    # which characters use CR_Mannequin_FootIK (referencers)
    opts = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True)
    out.append("FootIK referenced by: %s" % [str(r) for r in ar.get_referencers('/Game/Characters/Mannequins/Rigs/CR_Mannequin_FootIK', opts)])
    out.append("BasicFootIK referenced by: %s" % [str(r) for r in ar.get_referencers('/Game/Characters/Mannequins/Rigs/CR_Mannequin_BasicFootIK', opts)])
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump401.txt", "w", encoding="utf-8").write("\n".join(out))
