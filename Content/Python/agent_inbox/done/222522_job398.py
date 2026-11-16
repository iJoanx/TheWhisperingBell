import unreal
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
try:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for a in ar.get_assets_by_path('/Game/Animations/Mixamo', recursive=True):
        o = a.get_asset()
        extra = ''
        if isinstance(o, unreal.AnimSequence):
            sk = o.get_editor_property('skeleton')
            extra = "skeleton %s, %.2fs, root motion %s" % (sk.get_path_name() if sk else None, o.get_play_length() if hasattr(o, 'get_play_length') else -1, o.get_editor_property('enable_root_motion'))
        elif isinstance(o, unreal.SkeletalMesh):
            extra = "skeleton %s, bones %d" % (o.skeleton.get_path_name() if o.skeleton else None, len(o.skeleton.get_editor_property('bone_tree')) if False else -1)
        out.append("%s [%s] %s" % (a.package_name, a.asset_class_path.asset_name, extra))
    # Hope's mesh + skeleton
    bp = unreal.load_asset('/Game/ThirdPerson/Blueprints/CBP_PC_Hope')
    cdo = unreal.get_default_object(bp.generated_class())
    for c in cdo.get_components_by_class(unreal.SkeletalMeshComponent):
        m = c.get_editor_property('skeletal_mesh_asset')
        out.append("Hope mesh %s skeleton %s" % (m.get_path_name() if m else None, m.skeleton.get_path_name() if m else None))
    for p in ('/Game/Characters/Mannequins/Rigs/IK_Mannequin', '/Game/Characters/Mannequins/Rigs/RTG_Mannequin'):
        out.append("%s exists %s" % (p, unreal.EditorAssetLibrary.does_asset_exist(p)))
    for k in ('IKRigController', 'IKRetargeterController', 'IKRetargetBatchOperation', 'IKRigDefinitionFactory', 'IKRetargetFactory', 'RetargetChainSettings'):
        out.append("%s: %s" % (k, hasattr(unreal, k)))
    if hasattr(unreal, 'IKRigController'):
        out.append("IKRigController: %s" % [m for m in dir(unreal.IKRigController) if not m.startswith('_')][:80])
    if hasattr(unreal, 'IKRetargeterController'):
        out.append("IKRetargeterController: %s" % [m for m in dir(unreal.IKRetargeterController) if not m.startswith('_')][:120])
    if hasattr(unreal, 'IKRetargetBatchOperation'):
        out.append("Batch: %s" % [m for m in dir(unreal.IKRetargetBatchOperation) if not m.startswith('_')])
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump398.txt", "w", encoding="utf-8").write("\n".join(out))
