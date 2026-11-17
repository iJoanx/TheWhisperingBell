import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
B = '/Game/ThirdPerson/Blueprints/'
def cmc_of(bp): return unreal.get_default_object(bp.generated_class()).get_editor_property('character_movement')
try:
    m = unreal.load_asset(B + 'BP_Master_Familiar')
    c = cmc_of(m); c.modify(); m.modify()
    c.set_editor_property('ignore_client_movement_error_checks_and_correction', True)
    c.set_editor_property('server_accept_client_authoritative_position', True)
    unreal.BlueprintEditorLibrary.compile_blueprint(m)
    for n in ('BP_Master_Familiar', 'CBP_Familiar_Rat', 'CBP_Rat_Aalayah', 'CBP_Rat_Cookie', 'CBP_Rat_Milka'):
        bp = unreal.load_asset(B + n)
        if n != 'BP_Master_Familiar': unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        c = cmc_of(bp)
        out.append("%s: ignore=%s accept=%s" % (n, c.get_editor_property('ignore_client_movement_error_checks_and_correction'), c.get_editor_property('server_accept_client_authoritative_position')))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1200:])
open(D + "dump496.txt", "w").write("\n".join(out))
