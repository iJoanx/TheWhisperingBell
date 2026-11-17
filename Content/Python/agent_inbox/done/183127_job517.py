import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump517.txt", "w", encoding="utf-8").write("\n".join(out))
B = '/Game/ThirdPerson/Blueprints/'
try:
    for n in ('CBP_Familiar_Rat', 'CBP_Rat_Aalayah', 'CBP_Rat_Cookie', 'CBP_Rat_Milka', 'BP_Master_PC'):
        bp = unreal.load_asset(B + n)
        scs = bp.get_editor_property('simple_construction_script')
        for nd in scs.get_all_nodes():
            t = nd.get_editor_property('component_template')
            name = str(nd.get_editor_property('internal_variable_name'))
            parent = str(nd.get_editor_property('parent_component_or_variable_name'))
            sock = str(nd.get_editor_property('attach_to_name'))
            owner_scs = nd.get_outer().get_outer().get_name() if nd.get_outer() else '?'
            extra = ''
            if isinstance(t, unreal.SkeletalMeshComponent):
                m = t.get_editor_property('skeletal_mesh_asset'); extra = " mesh=%s" % (m.get_name() if m else None)
            if isinstance(t, unreal.StaticMeshComponent):
                m = t.get_editor_property('static_mesh'); extra = " mesh=%s" % (m.get_name() if m else None)
            log("%s: %s [%s] parent=%s socket=%s%s" % (n, name, t.get_class().get_name() if t else None, parent, sock, extra))
    m = unreal.load_asset('/Game/Characters/Rat/Meshes/SKM_Rat_FullBody')
    mod = unreal.SkeletonModifier(); mod.set_skeletal_mesh(m)
    log("SKM_Rat_FullBody has head: %s" % ('head' in [str(b) for b in mod.get_all_bone_names()]))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
