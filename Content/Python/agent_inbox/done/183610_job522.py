import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump522.txt", "w", encoding="utf-8").write("\n".join(out))
REN = [('face', 'head'), ('face_02', 'head_02'), ('face_03', 'head_03'), ('face_03_end', 'head_03_end'), ('face_03_end_end', 'head_03_end_end')]
MESHES = ['/Game/Characters/Rat/Meshes/SKM_Rat_FullBody', '/Game/Characters/Rat/Meshes/SKM_Rat_Body',
          '/Game/Characters/Aalayah/Meshes/Rat', '/Game/Characters/Aalayah/Meshes/Rat_Body', '/Game/Characters/Aalayah/Meshes/Rat_Test']
ANIMS = ['/Game/Characters/Aalayah/Animations/Aalayah_Idle_02', '/Game/Characters/Aalayah/Animations/Aalayah_Jump', '/Game/Characters/Aalayah/Animations/Aalayah_Run']
AL = unreal.AnimationLibrary
try:
    # 1) meshes (each commit may show the Merge dialog -> Merge)
    for mp in MESHES:
        m = unreal.load_asset(mp)
        mod = unreal.SkeletonModifier(); mod.set_skeletal_mesh(m)
        names = [str(b) for b in mod.get_all_bone_names()]
        done = [o for o, n in REN if o in names and mod.rename_bone(o, n)]
        if done:
            ok = mod.commit_skeleton_to_skeletal_mesh()
        else:
            ok = 'nothing to rename'
        mod2 = unreal.SkeletonModifier(); mod2.set_skeletal_mesh(m)
        log("MESH %s renamed %s commit=%s -> %s | skeleton=%s" % (mp.split('/')[-1], done, ok, [str(b) for b in mod2.get_all_bone_names() if 'face' in str(b) or 'head' in str(b)], m.get_editor_property('skeleton').get_path_name()))
    # 2) animation tracks
    for ap in ANIMS:
        an = unreal.load_asset(ap)
        model = an.get_editor_property('data_model_interface'); ctrl = an.get_editor_property('controller')
        tracks = [str(t) for t in AL.get_animation_track_names(an)]
        moved = []
        ctrl.open_bracket(unreal.Text("Rename face bones to head"), True)
        for o, n in REN:
            if o not in tracks: continue
            pos = AL.get_raw_track_position_data(an, o); rot = AL.get_raw_track_rotation_data(an, o); scl = AL.get_raw_track_scale_data(an, o)
            if n not in tracks:
                ctrl.add_bone_curve(n, True) if hasattr(ctrl, 'add_bone_curve') else ctrl.add_bone_track(n, True)
            ctrl.set_bone_track_keys(n, pos, rot, scl, True)
            ctrl.remove_bone_track(o, True)
            moved.append("%s->%s(%d keys)" % (o, n, len(pos)))
        ctrl.close_bracket(True)
        after = [str(t) for t in AL.get_animation_track_names(an) if 'face' in str(t) or 'head' in str(t)]
        log("ANIM %s %s -> tracks now %s" % (ap.split('/')[-1], moved, after))
    log("dirty: %s" % [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
