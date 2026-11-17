import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump515.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    m = unreal.load_asset('/Game/Characters/Rat/Meshes/SKM_Rat_FullBody')
    sk = m.get_editor_property('skeleton')
    log("mesh skeleton: %s" % sk.get_path_name())
    assert sk.get_path_name().startswith('/Game/Characters/Rat/Meshes/Rat_Skeleton'), "unexpected skeleton"
    mod = unreal.SkeletonModifier(); mod.set_skeletal_mesh(m)
    before = [str(b) for b in mod.get_all_bone_names()]
    assert 'face' in before and 'head' not in before, before
    ok = mod.rename_bone('face', 'head'); log("rename_bone: %s" % ok)
    ok = mod.commit_skeleton_to_skeletal_mesh(); log("commit: %s" % ok)
    mod2 = unreal.SkeletonModifier(); mod2.set_skeletal_mesh(m)
    after = [str(b) for b in mod2.get_all_bone_names()]
    log("mesh bones now: %s" % [b for b in after if 'face' in b or 'head' in b])
    # skeleton asset bone list
    try:
        names = [str(n) for n in unreal.AnimationLibrary.get_bone_names(sk)] if hasattr(unreal.AnimationLibrary, 'get_bone_names') else None
    except Exception as e: names = "err %s" % str(e)[:80]
    log("skeleton asset (face/head): %s" % ([n for n in names if 'face' in n or 'head' in n] if isinstance(names, list) else names))
    abp = unreal.load_asset('/Game/Characters/Aalayah/Blueprints/ABP_Aalayah')
    try: log("ABP_Aalayah target skeleton: %s" % abp.get_editor_property('target_skeleton').get_path_name())
    except Exception as e: log("abp skel err %s" % str(e)[:100])
    log("dirty: %s" % [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages() if 'Rat' in p.get_name()])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
