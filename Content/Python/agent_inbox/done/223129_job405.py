import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
def dump(): open(D + "dump405.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    AG = '/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed1.ABP_Unarmed1:AnimGraph'
    try: out.append(str(dumpnodes(AG))[:2500])
    except Exception as e: out.append("dumpnodes err " + str(e)[:200])
    # Gol'kosh foot IK rig
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/ControlRigDeveloper', 'ControlRigBlueprint')):
        if 'FootIK' in str(a.asset_name): out.append("CR " + str(a.package_name))
    cr = None
    for a in ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/ControlRigDeveloper', 'ControlRigBlueprint')):
        if str(a.asset_name) == 'CR_Mannequin_BasicFootIK': cr = a.get_asset()
    m = cr.get_model()
    out.append("=== BasicFootIK nodes")
    for n in m.get_nodes():
        try: sp = n.get_script_struct().get_name() if n.get_script_struct() else ''
        except Exception: sp = ''
        line = "%s [%s]" % (n.get_node_path(), sp or n.get_class().get_name())
        pins = []
        for p in n.get_pins():
            d = p.get_default_value()
            if p.get_direction() in (unreal.RigVMPinDirection.INPUT, unreal.RigVMPinDirection.VISIBLE, unreal.RigVMPinDirection.IO) and d and len(d) < 60:
                pins.append("%s=%s" % (p.get_name(), d))
        out.append(line + " " + " ".join(pins)[:300])
    out.append("=== links")
    for l in m.get_links():
        out.append(l.get_source_pin().get_pin_path() + " -> " + l.get_target_pin().get_pin_path())
    # water materials
    out.append("=== water materials")
    for cls in (('/Script/Engine', 'Material'), ('/Script/Engine', 'MaterialInstanceConstant')):
        for a in ar.get_assets_by_class(unreal.TopLevelAssetPath(*cls)):
            pn = str(a.package_name)
            if 'ater' in pn and not pn.startswith('/Engine') and '/Water/' not in pn[:7]: out.append(cls[1] + " " + pn)
except Exception:
    import traceback; out.append(traceback.format_exc()[-1800:])
dump(); print("ok")
