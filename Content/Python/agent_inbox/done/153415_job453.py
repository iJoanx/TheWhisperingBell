import sys; sys.path.insert(0, r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_lib")
import importlib, h; importlib.reload(h)
from h import *
import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump453.txt", "w", encoding="utf-8").write("\n".join(out))
try:
    for gp in ('/Game/ThirdPerson/Blueprints/CBP_PC_GolKosh', '/Game/ThirdPerson/Blueprints/CBP_PC_Hope'):
        bp = unreal.load_asset(gp); cdo = unreal.get_default_object(unreal.load_object(None, gp + '.' + gp.split('/')[-1] + '_C'))
        m = cdo.get_editor_property('mesh'); cap = cdo.get_editor_property('capsule_component'); cmc = cdo.get_editor_property('character_movement')
        log("== %s parent=%s cmc=%s" % (gp.split('/')[-1], bp.get_editor_property('parent_class').get_name(), cmc.get_class().get_name()))
        log("  anim=%s meshRel=%s capsule half=%s r=%s eye=%s" % (m.get_editor_property('anim_class').get_path_name() if m.get_editor_property('anim_class') else None, m.get_editor_property('relative_location'), cap.get_editor_property('capsule_half_height'), cap.get_editor_property('capsule_radius'), cdo.get_editor_property('base_eye_height')))
        for pn in ('buoyancy', 'max_swim_speed', 'swim_run_speed', 'swim_sprint_speed', 'surface_eye_clearance', 'surface_swim_eye_clearance', 'swim_capsule_half_height', 'max_walk_speed', 'max_run_speed', 'max_sprint_speed'):
            try: log("  %s=%s" % (pn, cmc.get_editor_property(pn)))
            except Exception: log("  %s n/a" % pn)
    for an in ('/Game/Characters/Golkosh/Animations/GK_Swim_Fw', '/Game/Characters/Golkosh/Animations/GK_Swim_Idle', '/Game/Characters/Hope/Animations/Hope_Swim_Fw', '/Game/Characters/Hope/Animations/Hope_Swim_Idle'):
        a = unreal.load_asset(an); L = a.get_play_length()
        zs = {}
        for t in [L * i / 6 for i in range(6)]:
            pose = unreal.AnimPoseExtensions.get_anim_pose_at_time(a, t, unreal.AnimPoseEvaluationOptions())
            for b in ('pelvis', 'head', 'hand_l', 'foot_l'):
                p = unreal.AnimPoseExtensions.get_bone_pose(pose, b, unreal.AnimPoseSpaces.WORLD).translation
                zs.setdefault(b, []).append((round(p.y), round(p.z)))
        log("%s len=%.2f rootmotion=%s " % (an.split('/')[-1], L, a.get_editor_property('enable_root_motion')) + " ".join("%s y/z=%s" % (b, v[:3]) for b, v in zs.items()))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
print("ok")
