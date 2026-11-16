import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
try:
    H = '/Game/ThirdPerson/Blueprints/CBP_PC_Hope.CBP_PC_Hope'
    bp = unreal.load_asset(H)
    cdo = unreal.get_default_object(bp.generated_class())
    abps = set()
    for c in cdo.get_components_by_class(unreal.SkeletalMeshComponent):
        ac = c.get_editor_property('anim_class')
        out.append("mesh comp %s anim class %s" % (c.get_name(), ac.get_path_name() if ac else None))
        if ac: abps.add(ac.get_path_name().split('.')[0])
    # also SCS components (BP-added)
    for g in call('list_graphs', {'blueprint': {'refPath': H}}):
        pass
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    allabp = ar.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'AnimBlueprint'))
    out.append("anim blueprints: %s" % [str(a.package_name) for a in allabp][:40])
    for a in allabp:
        p = str(a.package_name)
        if 'Hope' in p or 'Manny' in p or 'Quinn' in p or 'Mannequin' in p or p in abps:
            abps.add(p)
    for p in sorted(abps):
        ref = p + '.' + p.split('/')[-1]
        try:
            gs = call('list_graphs', {'blueprint': {'refPath': ref}})
            out.append("== %s graphs: %s" % (p, [g['refPath'].split(':')[-1] for g in gs]))
            info_bp = unreal.load_asset(p)
            out.append("   modified: %s" % unreal.EditorAssetLibrary.get_metadata_tag(info_bp, 'none') )
        except Exception as e: out.append("%s err %s" % (p, str(e)[:200]))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump378.txt", "w").write("\n".join(out))
