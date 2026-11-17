import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
B = '/Game/ThirdPerson/Blueprints/'
try:
    for n in ('BP_Master_PC', 'CBP_PC_Hope', 'CBP_PC_GolKosh', 'CBP_PC_Fishgut', 'CBP_Familiar_Bolita', 'BP_Master_Familiar', 'CBP_Familiar_Rat', 'CBP_Rat_Milka', 'Backup_Familiars/CBP_Rat_Milka_Backup'):
        c = unreal.get_default_object(unreal.load_asset(B + n).generated_class())
        vals = []
        for k in ('MouseSensitivity', 'mouse_sensitivity', 'use_controller_rotation_yaw', 'use_controller_rotation_pitch'):
            try: vals.append("%s=%s" % (k, c.get_editor_property(k)))
            except Exception: pass
        out.append("%s: %s" % (n, ", ".join(vals)))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1200:])
open(D + "dump504.txt", "w").write("\n".join(out))
