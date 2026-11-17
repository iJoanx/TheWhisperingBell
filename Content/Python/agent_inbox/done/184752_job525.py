import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
B = '/Game/ThirdPerson/Blueprints/'
try:
    bp = unreal.load_asset(B + 'CBP_Familiar_Rat'); c = unreal.get_default_object(bp.generated_class()); m = c.get_editor_property('character_movement')
    bp.modify(); c.modify(); m.modify()
    c.set_editor_property('base_eye_height', 4.0)
    m.set_editor_property('surface_eye_clearance', 2.0)
    m.set_editor_property('surface_swim_eye_clearance', 3.0)
    m.set_editor_property('buoyancy', 1.0)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    for n in ('CBP_Familiar_Rat', 'CBP_Rat_Aalayah', 'CBP_Rat_Cookie', 'CBP_Rat_Milka'):
        b = unreal.load_asset(B + n)
        if n != 'CBP_Familiar_Rat': unreal.BlueprintEditorLibrary.compile_blueprint(b)
        cc = unreal.get_default_object(b.generated_class()); mm = cc.get_editor_property('character_movement')
        out.append("%s: eye=%.1f tread=%.1f swim=%.1f buoyancy=%.1f" % (n, cc.get_editor_property('base_eye_height'), mm.get_editor_property('surface_eye_clearance'), mm.get_editor_property('surface_swim_eye_clearance'), mm.get_editor_property('buoyancy')))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1200:])
open(D + "dump525.txt", "w").write("\n".join(out))
