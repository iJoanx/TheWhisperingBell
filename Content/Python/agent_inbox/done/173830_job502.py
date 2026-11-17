import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump502.txt", "w", encoding="utf-8").write("\n".join(out))
B = '/Game/ThirdPerson/Blueprints/'
RATS = ('CBP_Familiar_Rat', 'CBP_Rat_Aalayah', 'CBP_Rat_Cookie', 'CBP_Rat_Milka')
SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
SL = unreal.SubobjectDataBlueprintFunctionLibrary
def comp(bp, name):
    for hd in SDS.k2_gather_subobject_data_for_blueprint(bp):
        d = SL.get_data(hd)
        if str(SL.get_variable_name(d)) == name: return SL.get_object_for_blueprint(d, bp) if hasattr(SL, 'get_object_for_blueprint') else SL.get_object(d)
try:
    rat = unreal.load_asset(B + 'CBP_Familiar_Rat'); rat.modify()
    fp = comp(rat, 'FirstPersonCamera'); fp.modify()
    fp.set_editor_property('relative_location', unreal.Vector(0, 0, 0.6))
    fp.set_editor_property('relative_rotation', unreal.Rotator(pitch=90, yaw=90, roll=0))
    fp.set_editor_property('relative_scale3d', unreal.Vector(0.05, 0.05, 0.05))
    mos = comp(rat, 'MeshOwnerSee'); mos.modify()
    mos.set_editor_property('skeletal_mesh_asset', unreal.load_asset('/Game/Characters/Bolita/Meshes/Old/Bolita_Body'))
    mos.set_editor_property('anim_class', unreal.load_object(None, '/Game/Characters/Bolita/Blueprints/ABP_Bolita.ABP_Bolita_C'))
    cmc = unreal.get_default_object(rat.generated_class()).get_editor_property('character_movement'); cmc.modify()
    cmc.set_editor_property('can_walk_off_ledges_when_crouching', False)
    unreal.BlueprintEditorLibrary.compile_blueprint(rat)
    for n in RATS:
        bp = unreal.load_asset(B + n)
        if n != 'CBP_Familiar_Rat': unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        f = comp(bp, 'FirstPersonCamera'); m = comp(bp, 'MeshOwnerSee')
        c = unreal.get_default_object(bp.generated_class()).get_editor_property('character_movement')
        l = f.get_editor_property('relative_location'); r = f.get_editor_property('relative_rotation'); s = f.get_editor_property('relative_scale3d')
        log("%s: FP loc=(%.2f,%.2f,%.2f) rot=(p%.0f,y%.0f,r%.0f) scale=%.2f | MOS mesh=%s anim=%s | ledges_crouch=%s" % (n, l.x, l.y, l.z, r.pitch, r.yaw, r.roll, s.x,
            m.get_editor_property('skeletal_mesh_asset').get_name(), m.get_editor_property('anim_class').get_name(), c.get_editor_property('can_walk_off_ledges_when_crouching')))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
