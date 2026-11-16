import unreal
out = []
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
try:
    dirty = [str(p.get_name()) for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
    out.append("unsaved packages (%d): %s" % (len(dirty), [d for d in dirty if 'Houses/Meshes' not in d][:60]))
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    for bpn in ('/Game/ThirdPerson/Blueprints/CBP_PC_Hope', '/Game/Characters/Hope/Blueprints/CBP_Hope'):
        bp = unreal.load_asset(bpn)
        handles = sds.k2_gather_subobject_data_for_blueprint(bp)
        for hd in handles:
            d = unreal.SubobjectDataBlueprintFunctionLibrary.get_data(hd)
            o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(d)
            if isinstance(o, unreal.SkeletalMeshComponent):
                ac = o.get_editor_property('anim_class')
                out.append("%s: %s anim %s mesh %s" % (bpn.split('/')[-1], o.get_name(), ac.get_path_name() if ac else None,
                           o.get_editor_property('skeletal_mesh_asset').get_name() if o.get_editor_property('skeletal_mesh_asset') else None))
        par = bp.get_editor_property('parent_class')
        out.append("%s parent %s" % (bpn, par.get_path_name() if par else None))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1500:])
open(D + "dump380.txt", "w", encoding="utf-8").write("\n".join(out))
