import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump436.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    for an in ('Hope_Swim_Fw', 'Hope_Swim_Idle'):
        a = unreal.load_asset('/Game/Characters/Hope/Animations/' + an)
        L = a.get_play_length()
        log("== %s len %.2f rootmotion=%s rootlock=%s" % (an, L, a.get_editor_property('enable_root_motion'), a.get_editor_property('force_root_lock')))
        for t in (0.0, L * 0.25, L * 0.5, L * 0.75):
            pose = unreal.AnimPoseExtensions.get_anim_pose_at_time(a, t, unreal.AnimPoseEvaluationOptions())
            s = "t=%.2f" % t
            for b in ('root', 'pelvis', 'head', 'hand_l', 'hand_r', 'foot_l', 'foot_r'):
                p = unreal.AnimPoseExtensions.get_bone_pose(pose, b, unreal.AnimPoseSpaces.WORLD).translation
                s += " %s(%.0f,%.0f,%.0f)" % (b, p.x, p.y, p.z)
            log(s)
    for p in ('/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed1.ABP_Unarmed1:AnimGraph.AnimGraphNode_StateMachine_1.MainStates',
              '/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed1.ABP_Unarmed1:AnimGraph.AnimGraphNode_StateMachine_0.Locomotion'):
        try:
            import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
            from h import nodes, info
            log("== " + p.split('.')[-1] + ": " + str([r.split('.')[-1] for r in nodes(p)]))
        except Exception as e: log("sm err " + str(e)[:150])
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
