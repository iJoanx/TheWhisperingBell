import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
B = '/Game/ThirdPerson/Blueprints/'
try:
    bp = unreal.load_asset(B + 'CBP_Familiar_Rat'); c = unreal.get_default_object(bp.generated_class()); m = c.get_editor_property('character_movement')
    bp.modify(); c.modify(); m.modify()
    c.set_editor_property('base_eye_height', -3.4)          # where the first-person camera really is (below the capsule centre)
    m.set_editor_property('surface_eye_clearance', 1.0)     # camera 1 cm above the water when treading
    m.set_editor_property('surface_swim_eye_clearance', 0.5)
    m.set_editor_property('surface_bob_height', 0.0)        # no bob: it would lift the capsule clear of the water
    m.set_editor_property('swim_exit_immersion', 0.02)      # stay swimming with only a sliver of capsule submerged
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    for n in ('CBP_Familiar_Rat', 'CBP_Rat_Aalayah', 'CBP_Rat_Cookie', 'CBP_Rat_Milka'):
        b = unreal.load_asset(B + n)
        if n != 'CBP_Familiar_Rat': unreal.BlueprintEditorLibrary.compile_blueprint(b)
        cc = unreal.get_default_object(b.generated_class()); mm = cc.get_editor_property('character_movement')
        eye = cc.get_editor_property('base_eye_height'); tr = mm.get_editor_property('surface_eye_clearance'); sw = mm.get_editor_property('surface_swim_eye_clearance')
        imm = lambda cl: max(0.0, min(1.0, (5.0 - (cl - eye)) / 10.0))
        out.append("%s: eye=%.1f tread=%.1f swim=%.1f bob=%.1f exit=%.2f -> capsule submerged treading %.0f%%, swimming %.0f%%" % (n, eye, tr, sw, mm.get_editor_property('surface_bob_height'), mm.get_editor_property('swim_exit_immersion'), imm(tr) * 100, imm(sw) * 100))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1200:])
open(D + "dump529.txt", "w").write("\n".join(out))
