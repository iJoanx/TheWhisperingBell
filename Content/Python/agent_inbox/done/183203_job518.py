import unreal
D = r"C:\Users\Admin\Documents\Unreal Projects\TheWhisperingBell\Content\Python\agent_inbox\\"
out = []
def log(s):
    out.append(str(s)); open(D + "dump518.txt", "w", encoding="utf-8").write("\n".join(out))
B = '/Game/ThirdPerson/Blueprints/'
SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SL = unreal.SubobjectDataBlueprintFunctionLibrary
try:
    log("SL funcs: %s" % [f for f in dir(SL) if not f.startswith('_')])
    for n in ('CBP_Familiar_Rat', 'CBP_Rat_Aalayah', 'CBP_Rat_Cookie', 'CBP_Rat_Milka'):
        bp = unreal.load_asset(B + n)
        hs = SDS.k2_gather_subobject_data_for_blueprint(bp)
        names = {}
        for hd in hs:
            d = SL.get_data(hd); names[str(hd)] = str(SL.get_variable_name(d))
        for hd in hs:
            d = SL.get_data(hd); vn = str(SL.get_variable_name(d))
            o = SL.get_object_for_blueprint(d, bp) if hasattr(SL, 'get_object_for_blueprint') else SL.get_object(d)
            sock = None
            for fn in ('get_socket_name',):
                if hasattr(SL, fn): sock = str(getattr(SL, fn)(d))
            try: ap = o.get_editor_property('attach_socket_name') if hasattr(o, 'get_editor_property') else None
            except Exception: ap = None
            par = None
            try:
                ph = SL.get_parent_handle(d) if hasattr(SL, 'get_parent_handle') else None
                par = str(SL.get_variable_name(SL.get_data(ph))) if ph else None
            except Exception: pass
            extra = ''
            if isinstance(o, unreal.SkeletalMeshComponent):
                m = o.get_editor_property('skeletal_mesh_asset'); extra = " mesh=%s" % (m.get_name() if m else None)
            elif isinstance(o, unreal.StaticMeshComponent):
                m = o.get_editor_property('static_mesh'); extra = " mesh=%s" % (m.get_name() if m else None)
            log("%s: %s [%s] parent=%s socket=%s attach_socket=%s owner=%s%s" % (n, vn, o.get_class().get_name() if o else None, par, sock, ap, o.get_outermost().get_name() if o else None, extra))
except Exception:
    import traceback; log(traceback.format_exc()[-1500:])
