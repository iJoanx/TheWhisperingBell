import unreal
OUT = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\dump907.txt"
L = []
H = "/Game/Level/WhisperingBell/Meshes/Props/Horse/Animations/"
try:
    sk = unreal.load_asset(H + "horse_Skeleton")
    mesh = unreal.load_asset(H + "horse")
    b = mesh.get_bounds()
    L.append("mesh bounds origin %s extent %s" % (b.origin, b.box_extent))
    APE = unreal.AnimPoseExtensions
    pose = APE.get_reference_pose(sk)
    for bn in ("Skeleton", "Base_bone_01", "root_bone_02", "Spine_base_03", "Spine_04_04", "Spine_05_05", "Spine_03_018", "Spine_02_019", "neck_01_020", "head_022", "tail_1_06", "hoof_b_L_014", "hoof_f_L_032", "hoof_f_R_037"):
        t = APE.get_bone_pose(pose, bn, unreal.AnimPoseSpaces.WORLD)
        L.append("%-14s loc %s rot %s" % (bn, t.translation, t.rotation.rotator()))
    # a few animation poses: where is the spine during walk/run (for saddle height)
    for an in ("Idle_1", "Walk_F", "Run_F"):
        a = unreal.load_asset(H + "horse_Anim_Skeleton_Skeleton_" + an)
        p = APE.get_anim_pose_at_time(a, 0.0, unreal.AnimPoseEvaluationOptions())
        t = APE.get_bone_pose(p, "Spine_04_04", unreal.AnimPoseSpaces.WORLD)
        h = APE.get_bone_pose(p, "head_022", unreal.AnimPoseSpaces.WORLD)
        hf = APE.get_bone_pose(p, "hoof_f_L_032", unreal.AnimPoseSpaces.WORLD)
        L.append("%s t0: spine4 %s head %s hoofF %s" % (an, t.translation, h.translation, hf.translation))
    hope_sk = unreal.load_asset("/Game/Characters/Hope/Meshes/Head/Hope_Manny_Rig_Skeleton")
    if hope_sk:
        hp = APE.get_reference_pose(hope_sk)
        for bn in ("root", "pelvis", "foot_l", "head"):
            try:
                t = APE.get_bone_pose(hp, bn, unreal.AnimPoseSpaces.WORLD); L.append("Hope %s %s" % (bn, t.translation))
            except Exception as e: L.append("Hope %s err %s" % (bn, e))
        ci = unreal.load_asset("/Game/Characters/Hope/Animations/MovementSystem/Crouch/Crouch_Idle")
        cp = APE.get_anim_pose_at_time(ci, 0.0, unreal.AnimPoseEvaluationOptions())
        L.append("Hope crouch pelvis %s" % APE.get_bone_pose(cp, "pelvis", unreal.AnimPoseSpaces.WORLD).translation)
    # blend space support check
    L.append("BlendSpace1DFactory %s  BlendSample %s" % (hasattr(unreal, "BlendSpaceFactory1D"), hasattr(unreal, "BlendSample")))
    for n in dir(unreal):
        if "BlendSpace" in n and "Factory" in n: L.append("factory: " + n)
except Exception:
    import traceback; L.append("ERROR " + traceback.format_exc())
open(OUT, "w", encoding="utf-8").write("\n".join(str(x) for x in L))
