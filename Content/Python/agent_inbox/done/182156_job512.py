import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump512.txt", "w", encoding="utf-8").write("\n".join(out))
B = '/Game/ThirdPerson/Blueprints/'
SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SL = unreal.SubobjectDataBlueprintFunctionLibrary
try:
    meshes = set()
    for n in ('CBP_Familiar_Rat', 'CBP_Rat_Aalayah', 'CBP_Rat_Cookie', 'CBP_Rat_Milka'):
        bp = unreal.load_asset(B + n)
        for hd in SDS.k2_gather_subobject_data_for_blueprint(bp):
            d = SL.get_data(hd); o = SL.get_object(d)
            if isinstance(o, unreal.SkeletalMeshComponent):
                m = o.get_editor_property('skeletal_mesh_asset'); a = o.get_editor_property('anim_class')
                log("%s.%s mesh=%s anim=%s" % (n, SL.get_variable_name(d), m.get_path_name() if m else None, a.get_name() if a else None))
                if m: meshes.add(m.get_path_name().split('.')[0])
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for mp in sorted(meshes):
        if 'Bolita' in mp or 'Hope' in mp: continue
        m = unreal.load_asset(mp); sk = m.get_editor_property('skeleton')
        log("\n== mesh %s skeleton=%s" % (mp, sk.get_path_name()))
        rs = m.get_editor_property('ref_skeleton') if False else None
        names = [str(sk.get_reference_pose().get_bone_names()[i]) for i in range(len(sk.get_reference_pose().get_bone_names()))] if hasattr(sk, 'get_reference_pose') else None
        try:
            mod = unreal.SkeletonModifier(); mod.set_skeletal_mesh(m)
            names = [str(b) for b in mod.get_all_bone_names()]
        except Exception as e: log("modifier err %s" % str(e)[:150])
        log("bones (%d): %s" % (len(names or []), names))
        faceish = [b for b in (names or []) if 'face' in b.lower() or 'head' in b.lower()]
        log("face/head bones: %s" % faceish)
        try:
            socks = [(s.get_editor_property('socket_name'), s.get_editor_property('bone_name')) for s in m.get_editor_property('sockets')] + [(s.get_editor_property('socket_name'), s.get_editor_property('bone_name')) for s in sk.get_editor_property('sockets')]
            log("sockets: %s" % socks)
        except Exception as e: log("sockets err %s" % str(e)[:120])
        pa = m.get_editor_property('physics_asset'); log("physics asset: %s" % (pa.get_path_name() if pa else None))
        meshes_on_sk = []; anims = []; other = []
        for r in ar.get_referencers(sk.get_path_name().split('.')[0], unreal.AssetRegistryDependencyOptions()):
            a = ar.get_assets_by_package_name(r)
            for x in a:
                c = str(x.asset_class_path.asset_name)
                (anims if c in ('AnimSequence', 'AnimMontage', 'BlendSpace', 'BlendSpace1D', 'AimOffsetBlendSpace', 'PoseAsset') else meshes_on_sk if c == 'SkeletalMesh' else other).append("%s [%s]" % (x.asset_name, c))
        log("skeletal meshes on this skeleton: %s" % meshes_on_sk)
        log("animation assets on this skeleton (%d): %s" % (len(anims), anims[:60]))
        log("other referencers: %s" % other[:40])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
