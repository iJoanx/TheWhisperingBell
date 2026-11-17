import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump519.txt", "w", encoding="utf-8").write("\n".join(out))
B = '/Game/ThirdPerson/Blueprints/'
SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SL = unreal.SubobjectDataBlueprintFunctionLibrary
try:
    for n in ('CBP_Familiar_Rat', 'CBP_Rat_Milka'):
        bp = unreal.load_asset(B + n)
        for hd in SDS.k2_gather_subobject_data_for_blueprint(bp):
            d = SL.get_data(hd); vn = str(SL.get_variable_name(d)); o = SL.get_object_for_blueprint(d, bp)
            if vn in ('FirstPersonCamera', 'MeshOwnerSee', 'Mesh'):
                s = ''
                for k in ('attach_socket_name',):
                    try: s += " %s=%s" % (k, o.get_editor_property(k))
                    except Exception as e: s += " %s=ERR" % k
                l = o.get_editor_property('relative_location'); sc = o.get_editor_property('relative_scale3d')
                if isinstance(o, unreal.SkeletalMeshComponent):
                    s += " mesh=%s anim=%s" % (o.get_editor_property('skeletal_mesh_asset').get_name(), (o.get_editor_property('anim_class').get_name() if o.get_editor_property('anim_class') else None))
                log("%s.%s loc=(%.2f,%.2f,%.2f) scale=%.2f%s" % (n, vn, l.x, l.y, l.z, sc.x, s))
    for mp in ('/Game/Characters/Rat/Meshes/SKM_Rat_Body', '/Game/Characters/Rat/Meshes/SKM_Rat_FullBody'):
        m = unreal.load_asset(mp); mod = unreal.SkeletonModifier(); mod.set_skeletal_mesh(m)
        log("%s skeleton=%s bones(face/head)=%s" % (mp.split('/')[-1], m.get_editor_property('skeleton').get_path_name(), [str(b) for b in mod.get_all_bone_names() if 'face' in str(b) or 'head' in str(b)]))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
