import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
try:
    hb = unreal.load_asset('/Game/ThirdPerson/Blueprints/CBP_PC_Hope')
    cmc = unreal.get_default_object(unreal.load_object(None, '/Game/ThirdPerson/Blueprints/CBP_PC_Hope.CBP_PC_Hope_C')).get_editor_property('character_movement')
    cmc.modify(); hb.modify()
    cmc.set_editor_property('surface_eye_clearance', 16.0)
    unreal.BlueprintEditorLibrary.compile_blueprint(hb)
    cmc = unreal.get_default_object(unreal.load_object(None, '/Game/ThirdPerson/Blueprints/CBP_PC_Hope.CBP_PC_Hope_C')).get_editor_property('character_movement')
    out.append("SurfaceEyeClearance=%s SurfaceSwimEyeClearance=%s (not saved)" % (cmc.get_editor_property('surface_eye_clearance'), cmc.get_editor_property('surface_swim_eye_clearance')))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1200:])
open(D + "dump444.txt", "w", encoding="utf-8").write("\n".join(out))
