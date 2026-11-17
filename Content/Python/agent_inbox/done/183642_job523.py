import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump523.txt", "w", encoding="utf-8").write("\n".join(out))
REN = [('face', 'head'), ('face_02', 'head_02'), ('face_03', 'head_03'), ('face_03_end', 'head_03_end'), ('face_03_end_end', 'head_03_end_end')]
ANIMS = ['/Game/Characters/Aalayah/Animations/Aalayah_Idle_02', '/Game/Characters/Aalayah/Animations/Aalayah_Jump', '/Game/Characters/Aalayah/Animations/Aalayah_Run']
AL = unreal.AnimationLibrary
try:
    for ap in ANIMS:
        an = unreal.load_asset(ap)
        model = an.get_editor_property('data_model_interface'); ctrl = an.get_editor_property('controller')
        try: ctrl.close_bracket(False)
        except Exception: pass
        tracks = [str(t) for t in model.get_bone_track_names()]
        nkeys = model.get_number_of_keys()
        log("%s keys=%d face/head tracks=%s" % (ap.split('/')[-1], nkeys, [t for t in tracks if 'face' in t or 'head' in t]))
        moved = []
        for o, n in REN:
            if o not in tracks:
                continue
            pos, rot, scl = [], [], []
            for f in range(nkeys):
                t = AL.get_bone_pose_for_frame(an, o, f, False)
                pos.append(t.translation); rot.append(t.rotation); scl.append(t.scale3d)
            if n in tracks:
                ctrl.remove_bone_track(n, False)   # empty leftover from the failed attempt
            ctrl.add_bone_track(n, False)
            ctrl.set_bone_track_keys(n, pos, rot, scl, False)
            ctrl.remove_bone_track(o, False)
            moved.append("%s->%s" % (o, n))
        # sanity: compare the new head pose with what the face pose was at a middle frame
        after = [str(t) for t in model.get_bone_track_names() if 'face' in str(t) or 'head' in str(t)]
        log("   moved %s -> tracks now %s" % (moved, after))
    log("dirty: %s" % [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
