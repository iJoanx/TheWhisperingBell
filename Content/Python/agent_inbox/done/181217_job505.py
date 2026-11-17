import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
B = '/Game/ThirdPerson/Blueprints/'
try:
    for n in ('CBP_Rat_Aalayah', 'CBP_Rat_Cookie', 'CBP_Rat_Milka', 'CBP_Familiar_Rat'):
        bp = unreal.load_asset(B + n); c = unreal.get_default_object(bp.generated_class())
        before = c.get_editor_property('MouseSensitivity')
        if before != 0.5:
            bp.modify(); c.modify(); c.set_editor_property('MouseSensitivity', 0.5)
            unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        c = unreal.get_default_object(bp.generated_class())
        out.append("%s: MouseSensitivity %s -> %s" % (n, before, c.get_editor_property('MouseSensitivity')))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1200:])
open(D + "dump505.txt", "w").write("\n".join(out))
