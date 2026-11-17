import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
B = '/Game/ThirdPerson/Blueprints/'
def setj(n, z, hold):
    bp = unreal.load_asset(B + n); c = unreal.get_default_object(bp.generated_class()); m = c.get_editor_property('character_movement')
    bp.modify(); c.modify(); m.modify()
    m.set_editor_property('jump_z_velocity', z); c.set_editor_property('jump_max_hold_time', hold)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
try:
    setj('BP_Master_PC', 300.0, 0.27)
    setj('BP_Master_Familiar', 300.0, 0.27)
    setj('CBP_PC_GolKosh', 360.0, 0.33)
    g = 980.0
    for n in ('BP_Master_PC', 'CBP_PC_Hope', 'CBP_PC_GolKosh', 'CBP_PC_Fishgut', 'CBP_Familiar_Bolita', 'CBP_Familiar_Rat', 'CBP_Rat_Aalayah', 'CBP_Rat_Cookie', 'CBP_Rat_Milka', 'BP_Master_Familiar'):
        bp = unreal.load_asset(B + n)
        if not n.startswith('BP_Master') and n != 'CBP_PC_GolKosh': unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        c = unreal.get_default_object(bp.generated_class()); m = c.get_editor_property('character_movement')
        z = m.get_editor_property('jump_z_velocity'); hld = c.get_editor_property('jump_max_hold_time'); gs = m.get_editor_property('gravity_scale')
        base = z * z / (2 * g * gs)
        out.append("%s: JumpZ=%.0f hold=%.2f gravity=%.2f -> tap(~0.1s) ~%.0f cm, full hold ~%.0f cm" % (n, z, hld, gs, base + z * min(0.1, hld), base + z * hld))
except Exception:
    import traceback; out.append(traceback.format_exc()[-1200:])
open(D + "dump511.txt", "w").write("\n".join(out))
