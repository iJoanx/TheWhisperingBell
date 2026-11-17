import unreal, os
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
S = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Source\TheWhisperingBell\\"
out = []
for f, n in (("Public\\TWBAnimStyleLibrary.h", "CycleAnimStepRate"), ("Private\\TWBAnimStyleLibrary.cpp", "SetComponentTickInterval"), ("Public\\TWBCharacter.h", "NotifyControllerChanged"), ("Private\\TWBCharacter.cpp", "ApplyAnimStepToCharacter(this)"), ("Private\\TWBCharacterMovementComponent.cpp", "swim code v6")):
    d = open(S + f, 'rb').read(); out.append("%s size=%d ok=%s" % (f, len(d), n.encode() in d))
B = '/Game/ThirdPerson/Blueprints/'
try:
    for m in ('BP_Master_PC', 'BP_Master_Familiar'):
        bp = unreal.load_asset(B + m); cdo = unreal.get_default_object(bp.generated_class())
        bp.modify(); cdo.set_editor_property('jump_max_hold_time', 0.2)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    for n in ('BP_Master_PC', 'CBP_PC_Hope', 'CBP_PC_GolKosh', 'CBP_PC_Fishgut', 'CBP_Familiar_Bolita', 'BP_Master_Familiar', 'CBP_Familiar_Rat', 'CBP_Rat_Aalayah', 'CBP_Rat_Cookie', 'CBP_Rat_Milka'):
        bp = unreal.load_asset(B + n)
        if not n.startswith('BP_Master'): unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        cdo = unreal.get_default_object(bp.generated_class())
        out.append("%s jump_max_hold_time=%.2f jumpZ=%.0f" % (n, cdo.get_editor_property('jump_max_hold_time'), cdo.get_editor_property('character_movement').get_editor_property('jump_z_velocity')))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1000:])
open(D + "dump499.txt", "w").write("\n".join(out))
